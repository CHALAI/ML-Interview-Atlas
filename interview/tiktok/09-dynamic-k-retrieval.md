# TikTok 面试备考 · 09 召回到排序的动态 K

[同类练习与自测](../study/04-ml-systems.md#2-从召回到排序再验证用户收益)

**MLE / RS · Hard**。材料标为单次报告，日期为 2026-01-28，出现在现场系统设计或研究轮。

## 先定谁是参考答案

要决定的是**每个请求送多少候选进精排**。固定一个大候选预算 `K_ref`，例如 1,000，在同一份请求、特征和模型版本上跑完精排与重排，得到参考 Top-N。对任意候选前缀 `C_K`，先测 `|C_K ∩ TopN_ref| / |TopN_ref|`。这个比率回答「参考结果有多少还在精排能看见的集合里」。送进精排的候选有多少入选，其分母随 K 一起变，可用来描述效率。候选之间可能影响排序和多样性重排，所以还要实际重跑小 K 的管线，比较最终结果与线上用户指标。大 K 是可复现的参考配置。[候选生成与排序的两阶段架构](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/)

参考 Top-N 受合规和候选不足等因素影响，可能少于 N 条。分母用该请求实际产出的参考条数。参考为空时单报空结果率，覆盖率在有参考结果的请求上比较。

## 三种选 K 的方法

| 方法 | 怎么拿到信号 | 什么时候用 |
| --- | --- | --- |
| 直接预测预算档位 | 在宽召回日志上求达到目标覆盖率的最短前缀，把它映射到几个 K 档。精排成本和覆盖率一起验收 | 需要简单控制面、只有少数预设预算档位。参考模型换版本时重新生成标签 |
| 预测候选存活概率 | 用宽召回的参考结果训练轻量模型，估计每项进入参考 Top-N 的概率 `pᵢ`。允许改候选顺序时，可按概率筛选再限额。必须保留召回前缀时，直接对前缀之外的概率求和 | 需要按请求解释为何扩大 K，又能在一套概率上调整策略 |
| 联合学习召回和预算路由 | 训练过程中把精排代价和保留相关候选的信号一起纳入目标 | 有能力联合更新召回与排序，且能做完整影子回放和回滚时再尝试 |

**训练与校准。** 特征只用精排前可获得的数据，如会话意图、召回来源、候选重复度、分差和多样性。线上队列压力可作为预算约束。历史日志中 K 以外的项目没有被精排，需用影子宽召回或受控的大 K 样本补标签。按时间划分训练和校准集，用可靠性图、Brier score 和实际漏项数检验校准。可比较 Platt、isotonic 和温度缩放，分别检查头部／长尾和不同召回来源。[Guo 等 · 概率校准](https://proceedings.mlr.press/v70/guo17a.html)

## 一个可解释的规则 · 限制预计漏掉的 Top-N 项数

如果前缀外各候选的存活概率分别为 `pᵢ`，预计漏项数就是前缀之外的概率之和，由期望的线性性得到。举例，五个候选的概率是 `[0.8,0.6,0.35,0.15,0.1]`。取前三项预计漏掉 0.25 项，取前四项预计漏掉 0.1 项。若允许预计漏 0.2 项就取四个。这个预算看的是**平均漏项数**，线上另测出现严重漏项的比例。

```python
from math import isclose, isfinite


def choose_prefix(probabilities, min_k, max_k, miss_budget):
    """入参为按召回顺序排列的有限概率，返回 (K, 预计漏项是否达标)。"""
    if not 0 <= min_k <= max_k or not isfinite(miss_budget) or miss_budget < 0:
        raise ValueError("invalid K bounds or miss budget")
    if any(not 0 <= p <= 1 for p in probabilities):
        raise ValueError("each probability must be in [0, 1]")

    def meets_budget(missed):
        return missed <= miss_budget or isclose(missed, miss_budget, rel_tol=1e-12)

    size = len(probabilities)
    floor, k = min(min_k, size), min(max_k, size)
    omitted = sum(probabilities[i] for i in range(k, size))
    if not meets_budget(omitted):
        return k, False

    while k > floor and meets_budget(omitted + probabilities[k - 1]):
        omitted += probabilities[k - 1]
        k -= 1
    return k, True


p = [0.8, 0.6, 0.35, 0.15, 0.1]
assert choose_prefix(p, min_k=2, max_k=5, miss_budget=0.2) == (4, True)
assert choose_prefix(p, min_k=2, max_k=3, miss_budget=0.2) == (3, False)
assert choose_prefix([], min_k=2, max_k=5, miss_budget=0.2) == (0, True)
assert choose_prefix([0.8, 0.1, 0.2], min_k=1, max_k=1, miss_budget=0.3) == (1, True)
assert choose_prefix([0.0, 0.0], min_k=1, max_k=2, miss_budget=0) == (1, True)
```

**上线。** 用固定 K 服务线上流量，影子实验回放不同预算下的参考覆盖率、最终 Top-N 表现和精排耗时。再按用户分流，比较 CTR、有效互动、p95／p99、每请求精排候选数和 GPU 用量，按意图和长尾切片。设 `K_min`、`K_max`，记录选中的 K、预计漏项、是否撞上限和实际耗时。校准或上游模型版本异常时退回经过验证的固定预算。若必须先召回宽集合才能估计所有概率，这一版节省的是精排算力。要再降低召回开销，可在召回前预测预算档，或让候选支持按块扩召。

上一题见 [08 · Agent 工具调用系统设计](08-agent-tool-use-system-design.md)。
