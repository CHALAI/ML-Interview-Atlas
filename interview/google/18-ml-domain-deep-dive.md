# Google 面试备考 · 18 ML 基础与研究深挖

[同类练习与自测](../study/02-ml-foundations.md#4-用形状和证据定位故障)

**ML 技术口试与项目追问 · MLE / RS**。最近一次材料记录为 2026-09-12，覆盖电面、技术筛选和现场技术或研究轮。练习时可按「10 分钟简历、20 分钟基础与推导、15 分钟方向题、15 分钟项目深挖」计时，实际安排以邀请为准。

## 基础题 · 每个概念准备一个判断依据

| 问题 | 白板上要讲到哪里 |
| --- | --- |
| 欠拟合还是过拟合？ | 对照训练曲线、验证曲线和简单基线。训练误差也高时检查优化、特征与模型容量。训练好而验证差时检查泄漏、分布差异和样本量，再决定正则、早停或更多数据 |
| 为什么分类常用交叉熵？ | 类别概率模型的负对数似然就是交叉熵。Logistic regression 预测 `sigmoid(w·x+b)`，阈值 0.5 对应线性决策边界。多类用 softmax，梯度见下方 |
| SGD、Momentum、Adam 怎么选？ | 全批次梯度更稳定，每步计算更贵。小批次便于并行且保留噪声。Momentum 对历史梯度做平滑，Adam 还按坐标用二阶矩调节步长。对比时同时看学习率、训练预算和验证集效果 |
| 为什么 L1 容易给出精确的零？ | `λ·abs(w)` 在 0 点的次梯度是 `[−λ, λ]`。如果该坐标上的损失梯度绝对值不超过 `λ`，零可以满足该坐标的一阶最优条件。L1 约束的几何图像是角点落在坐标轴上。L2 的正则梯度随权重连续减小，通常产生收缩 |
| 似然、贝叶斯后验和困惑度怎么连起来？ | 似然是固定观察数据时的 `p(data given θ)`。最大似然估计选择让它最大的参数。贝叶斯后验还乘先验、再归一化。困惑度是 `exp(平均 token 负对数似然)`，跨模型比较时对齐语料、分词和计数方式 |

## 三个白板推导

1. **Softmax + 交叉熵。** 对正确类 `y`，损失写成 `logsumexp(z) − z[y]`。第一项对每个 logit 的导数是 `p[i]`，第二项在正确类贡献 `−1`，于是 `∂L/∂z[i] = p[i] − 1[i=y]`。二分类参数更新可接着写第 16 篇的 SGD 例子。
2. **Attention。** 写出 `Q = XWq`、`K = XWk`、`V = XWv`，按行做 `softmax(QKᵀ/√d_k + mask)V`，因果掩码屏蔽未来位置。相比 RNN 按时间步递推，训练时 Transformer 可以并行计算所有位置并直接连接远距离 token。全注意力仍要比较所有位置对，且自回归生成仍逐 token 进行。KV cache 省去历史 K/V 的重算，每个新 query 仍要访问可见的缓存，缓存空间随上下文长度线性增长。[Attention Is All You Need](https://arxiv.org/abs/1706.03762)
3. **残差块。** 若 `y = x + F(x)`，链式法则给出 `∇ₓL = ∇ᵧL + J_Fᵀ ∇ᵧL`。第一项来自恒等分支。在白板上先画两条反传路径，再写梯度和。

用下面的代码检查第一个推导。先减最大 logit，避免大正数直接取指数。

```python
from math import exp, isfinite, log


def softmax_cross_entropy(logits: list[float], target: int) -> tuple[float, list[float]]:
    if not 0 <= target < len(logits) or not all(isfinite(z) for z in logits):
        raise ValueError("require finite logits and a valid class index")
    peak = max(logits)
    shifted = [z - peak for z in logits]
    weights = [exp(z) for z in shifted]
    denom = sum(weights)
    gradient = [w / denom for w in weights]
    gradient[target] -= 1
    return log(denom) - shifted[target], gradient


loss, grad = softmax_cross_entropy([1000.0, 1000.0], 0)
assert abs(loss - log(2)) < 1e-12 and grad == [-0.5, 0.5]
loss, grad = softmax_cross_entropy([1000.0, -1000.0], 1)
assert loss == 2000.0 and grad == [1.0, -1.0]
```

## 按自己的方向加练

| 方向 | 高频追问 |
| --- | --- |
| LLM / NLP | 全参微调、LoRA、adapter、prefix tuning 各更新什么？LoRA 把更新写成低秩矩阵乘积。BPE 训练时反复合并高频相邻符号，BERT 的 WordPiece 用词表切分时优先匹配最长片段，SentencePiece 可直接用原始文本训练 BPE 或 Unigram 模型。采样时以 temperature 缩放 logits，top-k 限制候选个数，top-p 取累计概率达到阈值的最短前缀。MoE 追问路由、负载均衡和通信。说明何时用 RAG 引入外部事实，何时只需改变提示或训练模型行为。[LoRA](https://arxiv.org/abs/2106.09685) · [BERT 分词实现](https://github.com/google-research/bert/blob/master/tokenization.py) · [SentencePiece](https://github.com/google/sentencepiece) |
| 推荐 | 从第 16 篇练双塔召回与排序、冷启动和曝光偏差。再比较 ANN / LSH 的召回率、延迟、维度和索引成本。用人工复核后的错例校准阈值，留意申诉样本的选择偏差 |
| CV | 比较 CNN 的局部性与 ViT 的全局交互、训练数据需求和高分辨率成本。说清乘积量化如何通过子空间码本压缩检索向量，以及模型量化和剪枝能否提速为什么要在目标硬件上实测 |

**后训练与概率推导。** SFT 从示范学习，偏好优化从偏好信号学习，基于奖励的 RL 可以使用可验证任务结果。以 GRPO 的结果奖励版本为例，同一提示抽多个回答，用组内奖励的均值和标准差形成相对优势。再用新旧策略概率比更新，原方法使用裁剪与对参考策略的 KL 项。重要性采样通过目标分布与采样分布的概率比做重加权，要求采样分布覆盖目标分布。若奖励器只看关键词，模型可能复述关键词讨分。用独立验证器、人工抽检和专门的越界例子测试这个漏洞。流水线并行则把模型层切到不同设备，用微批次减少空闲，追问显存、跨设备通信和流水线气泡。[DeepSeekMath / GRPO](https://arxiv.org/abs/2402.03300)

**VAE 白板式。** 展开 `ELBO = E_q[log p(x|z)] − KL(q(z|x) || p(z))`。它来自 `log p(x) = ELBO + KL(q(z|x) || p(z|x))`，KL 非负所以是下界。重构项照顾数据，KL 正则潜变量分布。高斯潜变量写成 `z = μ + σ⊙ε`，其中 `ε ~ N(0,I)`，随机性由固定分布提供，梯度能回到 `μ, σ`。普通 AE 用确定性编码，VQ-VAE 将潜变量映射到离散码本。[Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114)

## 15 分钟项目深挖

带一两个自己做过的项目，每个都能回答：问题和基线是什么？为什么这个模型比两种备选更合适？用了哪些消融或切片支持结论？哪次尝试失败，下一步怎么验证？RS 方向额外练假设、相关工作和能推翻结论的实验，MLE 方向额外练上线成本和故障回退。

**把概念接到一条证据上**　先选一张自己的训练或评估图。用一句公式解释图上的异常，再说一个会造成同样现象的替代解释，以及该查哪项切片才能区分。例如验证损失上升时，把同源数据与新的来源分开评估，比较早停前后的结果，再判断主要问题来自过拟合还是来源偏移。

上一题见 [17 · 行为面试（Googliness）](17-googliness-behavioral.md)。推荐建模例子见 [16 · ML 系统设计](16-ml-system-design.md)。
