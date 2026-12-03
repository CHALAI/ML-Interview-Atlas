# TikTok 面试备考 · 12 MLE 基础口试

[同类练习与自测](../study/02-ml-foundations.md#1-从数组统计到可信评估)

**MLE / RS · Medium**。材料将频次标为 High，最近记录为 2026-10-15，覆盖电面、现场编码和项目深挖。用 30–60 秒回答一个概念：先给定义，再说机制，最后说一个边界或验收办法。

## 正则、归一化、损失

| 问题 | 白板答法 |
| --- | --- |
| Dropout 的训练与推理怎么缩放？ | 设丢弃概率为 `p`，掩码 `m ∼ Bernoulli(1−p)`。普通写法训练用 `m·x`，推理用 `(1−p)·x` 以匹配期望。PyTorch 等常用 inverted dropout，训练用 `m·x/(1−p)`，推理是恒等。以 `x=4, p=0.25` 为例，inverted dropout 的训练期望仍为 4。随机屏蔽让模型较少依赖某一组特征共同出现。具体效果看验证集。[PyTorch Dropout](https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout.html) |
| 深度网络过拟合怎么处理？ | 先确认训练误差降、验证误差升，检查泄漏和分布变化。在语义仍成立时做数据增强，扩大可学习的变化范围。早停减少继续拟合训练噪声的机会。Dropout 加激活噪声，权重衰减抑制参数幅度。迁移学习时可以冻结部分网络，减少要拟合的自由度。选一项做消融，再看失败切片 |
| BatchNorm 与 LayerNorm 怎么选？ | 以图像 BatchNorm 为例，每个通道在 batch 与空间轴上统计，训练用当前 batch 的统计量，通常在推理用训练期累计的运行统计量。对 `[B,T,C]` 用 LayerNorm 时，每个 token 沿自己的特征轴归一化，训练与推理都用当前输入统计。语言模型常用 LayerNorm 或只做均方根缩放的 RMSNorm，单个 token 的结果无需依赖同批其他请求。[PyTorch BatchNorm](https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm2d.html) · [PyTorch LayerNorm](https://docs.pytorch.org/docs/stable/generated/torch.nn.LayerNorm.html) |
| BCE、交叉熵、KL 和 MSE | Bernoulli 似然 `q^y(1−q)^(1−y)` 取负对数得到单样本 BCE `−y log q − (1−y) log(1−q)`，`q=sigmoid(z)` 时 logit 梯度为 `q−y`。多分类交叉熵 `H(P,Q)=−Σ_i P_i log Q_i=H(P)+KL(P∥Q)`。P 固定时，两者有相同的最优 Q，KL 可用于蒸馏或限制策略偏移。概率上做 MSE 也能评估分类，配合 sigmoid 优化时，梯度额外乘 `q(1−q)`，模型极度确信却预测错误时仍可能更新很慢。[第 01 题的稳定 BCE 实现](01-self-attention-and-cross-entropy.md) |

**分类指标口算。** TP=8、FP=2、FN=4，则精确率为 0.8、召回率为 2/3、F1 为 `2TP/(2TP+FP+FN)=16/22≈0.727`。ROC-AUC 衡量随机正例排在随机负例前的概率（并列算半次）。正类极少时，即使 FPR 小也可能产生很多假警报。此时看 PR 曲线和目标阈值的实际精确率，比较 PR-AUC 时注明正类比例和积分口径。

**口算追问。** 若 10,000 个样本只有 100 个正例，在某个阈值召回率为 80%、FPR 为 1%，则有 80 个 TP 和 99 个 FP，精确率约 44.7%。这个阈值是否可用，还要看复核容量和漏报代价。

**XGBoost 追问。** 单棵深树容易拟合局部噪声。Boosting 用多棵受约束的树加性拟合，较小学习率、限深、行列采样、叶权重正则和早停都可以限制拟合能力。轮数过多或数据泄漏时，仍须用验证集排查。

## Transformer 与后训练

- **注意力和 FFN。** `d_model=512, n_heads=8` 时每头 64 维，分数除以 8，缓和点积方差随维度增大的问题。注意力在 token 之间交换信息，FFN 对每个 token 做共享的非线性变换。RoPE 按位置旋转 Q、K，使它们的点积带有相对位置信号。FlashAttention 通过分块及在线 softmax 组织精确注意力运算，减少显存读写与完整分数矩阵的物化。[FlashAttention 论文](https://arxiv.org/abs/2205.14135)
- **推理性能。** Prefill 建立历史 KV，decode 每生成一个 token 复用这些 K/V。分页管理减少 KV 的分配碎片，连续批处理在每轮生成后让新请求补位。它们分别影响显存利用率和吞吐。压测要同时看首 token 延迟、生成间隔和并发吞吐。量化时说清量化的是权重、激活还是 KV，并分别验收质量和实际速度。[PagedAttention 论文](https://arxiv.org/abs/2309.06180)
- **SFT、DPO、PPO、GRPO。** SFT 用示范监督训练。手上有同一提示下的偏好对时可用 DPO，相对参考模型提高首选回答与落选回答的对数概率差。PPO 用策略采样与奖励更新，可用 critic 估计优势。GRPO 对同一提示采多个回答，用组内奖励估计相对优势，省去单独训练 critic。遇到可程序验证的奖励，仍要问奖励捷径和不同解法是否公平。[DPO 原论文](https://arxiv.org/abs/2305.18290) · [DeepSeekMath / GRPO](https://arxiv.org/abs/2402.03300)

## 多模态与推荐数学

**Caption-to-video。** 用配对的字幕和视频作正例，视频塔保留多个时间片的视觉特征，文本塔编码描述，训练两个塔做对比检索。同一视频的其他描述可作为多正例或从负例中排除。基线可以先用帧特征池化，再测对时间顺序敏感的查询是否需要时间建模。比较统一延迟档下的 Recall@K、困难样本命中率和端到端 p95。练模型代际比较时，任选两份报告按编码器、时序、训练信号和证据讲。例如 Qwen2.5-VL 报告讨论动态分辨率和绝对时间编码，Qwen3-VL 报告讨论 DeepStack 和显式文字时间戳对齐。选一项改动解释它能帮助什么任务，以及你会用什么消融验证。[Qwen2.5-VL](https://arxiv.org/abs/2502.13923) · [Qwen3-VL](https://arxiv.org/abs/2511.21631)

**Log-Q 推导。** 全量 softmax 分母的负例项是 `Σ_j exp(s_j)`。如果负例 `J` 按 `q(j)>0` 抽样，则 `E_q[exp(s_J)/q(J)] = Σ_j exp(s_j)`。用 m 次抽样近似这部分，单样本权重为 `exp(s_j)/(m q(j))`，相当于在该部分的 logit 上减去 `log q(j)+log m`。高频物品抽到的机会大，校正后单次贡献会下降。总是保留的正例写成单独一项。若用 in-batch negatives 或对候选去重，需要按实际抽样方式定义 Q。分母的估计无偏也不能直接推出取对数后的损失无偏。[双塔召回的采样偏差校正](https://research.google/pubs/sampling-bias-corrected-neural-modeling-for-large-corpus-item-recommendations/)

例如两个负例得分都为 0，抽中概率分别为 0.9 和 0.1。只抽一次时，校正后的负例项是 `1/0.9` 或 `1/0.1`，取期望正好为 2。这个例子也说明低概率样本一旦抽中，单次估计可能波动较大。

上一题见 [11 · 招聘经理终轮与行为面](11-hiring-manager-final-behavioral.md)。
