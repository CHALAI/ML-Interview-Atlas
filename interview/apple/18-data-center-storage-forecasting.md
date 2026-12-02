# Apple 面试备考 · 18 数据中心存储需求预测

**MLE · iCloud Senior · 45 分钟电面**。材料标为单次报告，日期为 2026-09-11。题目未指定数据口径、模型或指标，先说清要支持的容量决策，再分别回答单中心、100 个中心和新中心。

## 单中心 · 先定预测目标

每日新增写入、每日结束时的已占用容量、已预留的容量有不同含义。假设目标是预测每日结束时的占用 TB，先确定统计边界（逻辑数据还是实际磁盘占用）、当地日历、预测提前量和扩容周期。占用变化由写入、删除、保留策略和迁移共同决定。若满载时会拒绝写入，观测到的占用与写入量就可能低估原本的需求，需另外看拒绝或积压数据。

- **基线。** 明天用最近一天的值，或用上周同一天。若变化受固定周期影响，可再试 ETS，或加滞后、只用过去数据的滑动统计、节假日和预测时已知的迁移计划，训练滞后特征回归。
- **回测。** 按时间向前移动预测起点，训练和预处理都只用当时可见的数据。逐日重发的一天预测可以读取昨日真实值。在同一时刻发出的未来七天预测里，后几天不能拿已经发生后的真实用量当滞后特征。可按步长建直接预测模型，或递推时使用模型自己的预测。[滚动时间序列回测](https://otexts.com/fpp3/tscv.html)
- **指标与决策。** 用 MAE 看平均差多少 TB，再看低估幅度和在提前量内出现容量缺口的频率。零需求时绝对误差仍可算。若缺容量代价更高，可试上分位数预测，用历史回测检查实际需求落在预测分位数以下的比例。具体用哪个分位数由缺容量和留冗余的成本决定。

### Python 自测 · 逐日重发，两种基线同日期比较

```python
from statistics import mean


def baseline_mae(daily):
    """每天一项，缺测用 None，真实的零需求仍写 0。"""
    last_errors, weekly_errors = [], []
    for target in range(7, len(daily)):
        actual = daily[target]
        last, weekly = daily[target - 1], daily[target - 7]
        if actual is None or last is None or weekly is None:
            continue
        last_errors.append(abs(actual - last))
        weekly_errors.append(abs(actual - weekly))

    if not last_errors:
        return {"days": 0, "last_mae": None, "weekly_mae": None}
    return {
        "days": len(last_errors),
        "last_mae": mean(last_errors),
        "weekly_mae": mean(weekly_errors),
    }


assert baseline_mae([0, 3, 3, 4, 5, 6, 7, 0, 2]) == {
    "days": 2, "last_mae": 4.5, "weekly_mae": 0.5,
}
assert baseline_mae([0] * 8)["weekly_mae"] == 0
assert baseline_mae([1] * 7)["days"] == 0
assert baseline_mae([2] * 6 + [None, 0])["days"] == 0
```

## 100 个中心 · 单站模型还是共享模型？

用相同时间截止点比较各站独立模型和共享模型。共享模型可以用地区、机房容量、工作负载和上线天数等特征；滞后与滑动统计按站点各自计算。用少数站点的异常拖累其他站点时，按业务类型分组共享，或让数据充足的站点保留本地模型。评估同时看站点等权 MAE、按容量分层的误差和总容量曲线。总量误差较小也可能是各站的高估与低估互相抵消。需要全网风险分位数时，要保留站点间波动相关性，不能直接相加各站的 P90。

## 新中心 · 用上线前已知条件做留站回测

先从用途、地区和容量相近的旧站选参照，或用共享模型读取开站前可用的属性。用迁入计划、上量节奏和留存规则给出低、中、高场景。将参照站需求按容量比例缩放是一项待验证的假设。回测时选一个旧站模拟新站，完全排除它的历史数据，用当年开站时可见的属性和其他站点当时已有的数据做预测。比较刚开站与观察到第 7、30 天后更新的效果，确认哪类参照可迁移，再按实测数据调整。

上一题见 [17 · ML 基础与模型排错](17-ml-fundamentals-model-debugging.md)。
