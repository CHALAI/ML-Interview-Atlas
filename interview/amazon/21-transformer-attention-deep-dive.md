# Amazon 面试备考 · 21 Transformer 与 Attention 深挖

[同类练习与自测](../study/03-transformers.md#3-把整段前向改成增量推理)

**技术口试 · RS / MLE · Medium**。材料记录的讨论日期为 2026-09-28。练习先写注意力的张量形状，再从模型结构讲到长上下文和推理成本。

## 白板上先写这三个式子

- **形状与归一化。** 一个头的 `Q:[B,Lq,d_k]`、`K:[B,Lk,d_k]`、`V:[B,Lk,d_v]`。令 `S = Q Kᵀ / √d_k + M`，沿 key 轴做 `A = softmax(S, axis=-1)`，最后 `O = A V`。softmax 让每个 query 在可见 key 上得到非负且和为 1 的权重。实现时先减可见分数的最大值，再做指数运算。 [原始 Transformer §3.2](https://arxiv.org/html/1706.03762#S3.SS2)
- **为什么除以根号？** 假设单头的 Q、K 各分量独立、零均值且单位方差，每项乘积的方差为 1，`d_k` 项相加后的方差为 `d_k`。除以 `√d_k` 后方差约为 1，可缓解高维点积让 softmax 过早饱和。训练中真实分布可以偏离这些假设。 [原始 Transformer §3.2.1](https://arxiv.org/html/1706.03762#S3.SS2.SSS1)
- **RoPE 为什么含相对位置？** 没有位置编码且全可见时，self-attention 对输入重排等变。旋转 Q/K 可以把顺序加入打分。对第 `j` 对通道，位置 `m` 的向量用角度 `m·ω_j` 旋转。二维旋转 `R(θ)(x,y) = (x cosθ − y sinθ, x sinθ + y cosθ)`。于是 `(R(mω_j)q)ᵀ(R(nω_j)k) = qᵀ R((n−m)ω_j) k`。固定向量内容时，位置进入内积的方式只依赖偏移。增大可接受的位置编号后，还要按训练长度之外的检索距离和任务验证质量。 [RoFormer §3.2](https://arxiv.org/html/2104.09864)

## 架构、遮罩与生成

| 结构 | 信息怎么流 | 适合的任务 |
| --- | --- | --- |
| Encoder-only（BERT） | self-attention 的 Q/K/V 来自同一序列，有效 token 可双向读取 | 分类、序列标注、检索表示 |
| Decoder-only（LLaMA） | self-attention 走因果遮罩，位置 `i` 可读取 `j ≤ i` | 自回归补全、对话和生成 |
| Encoder–decoder | 编码器读源序列，解码器对已生成前缀做因果 self-attention。cross-attention 的 Q 来自解码器，K/V 来自编码器 | 翻译等条件生成 |

一个 Transformer 块还包括残差连接、归一化和逐位置 FFN。以 Pre-LN 为例，先做 `x ← x + Attn(LN(x))`，再做 `x ← x + FFN(LN(x))`。在分数上用 `-∞` 遮住不可读的 key，再做 softmax。padding mask 管 key 是否有效，因果遮罩管顺序，两者可以叠加。全遮挡的 query 行需约定零输出或跳过归一化。 [原始 Transformer §3](https://arxiv.org/html/1706.03762#S3) · [BERT](https://arxiv.org/abs/1810.04805) · [LLaMA](https://arxiv.org/html/2302.13971) · [Pre-LN](https://proceedings.mlr.press/v119/xiong20b.html)

解码时，greedy 每步选概率最大的 token，beam 保留多条高分候选前缀。top-p 按概率从高到低取概率和至少为 `p` 的最小集合，再按重新归一化后的概率抽样。 [Nucleus Sampling §3.1](https://arxiv.org/abs/1904.09751)

**手算遮罩。** 已缓存 3 个位置，再输入包含位置 3、4 的两个 token。位置从 0 开始，缓存中的位置 1 是 padding。按顺序叠加两种遮罩后，query 3 可见的 key 是 `{0,2,3}`，query 4 可见的 key 是 `{0,2,3,4}`。下笔前算出这个例子，便于查出把新块误当成从位置 0 起算的问题。

## 多头与长上下文成本

- **参数怎么算。** 在标准 MHA 中固定 `d_model`，令 `h·d_k = h·d_v = d_model`。Q/K/V 和输出投影的权重共 `4·d_model²`，忽略 bias，与一个 `d_model` 宽的头相同。各头有各自的投影和 softmax，可学到不同的关注分布。增加头数也会缩小单头宽度。 [原始 Transformer §3.2.2](https://arxiv.org/html/1706.03762#S3.SS2.SSS2)
- **缓存复用什么。** Prefill 处理输入并为每层写入 K/V。单步 decode 只计算新 token 的 Q/K/V，然后用新 Q 读取包括当前位置在内的缓存。上下文有 `T` 个 token 时，单步注意力分数的成本随 `T` 线性增长。若历史已有 `P` 个 token，新块第 `i` 行允许去看 `j ≤ P+i`，RoPE 也使用一致的绝对位置。完整前向与分块前向可以做等价测试。 [04 · 多头注意力、KV Cache 与 GQA](04-multi-head-attention-kv-cache.md)
- **MHA / GQA / MQA。** 设 Q 有 `Hq` 头，K/V 有 `Hkv` 头。MHA 用 `Hkv=Hq`，GQA 中每组 Q 共享一对 K/V 头，MQA 取 `Hkv=1`。在等宽 K/V 下，缓存字节数为 `2·B·层数·T·Hkv·每头维度·每元素字节数`。练习取单请求、32 层、32,768 token、头宽 128、BF16，则 32/8/1 个 KV 头分别约占 **16/4/0.5 GiB**。这是未分片的 KV 本身。共享 KV 可以减少读写量，仍由每个 query 头独立计算注意力。 [GQA 论文](https://arxiv.org/abs/2305.13245)
- **FlashAttention。** 把 Q/K/V 按块放进片上内存，维护逐行运行最大值和归一化分母，前向无需物化整个分数矩阵。反向可按块重算注意力。稠密注意力的算术复杂度随序列长度仍为二次，主要改善显存读写和中间存储。浮点结果允许正常舍入差异。 [FlashAttention 论文](https://arxiv.org/abs/2205.14135)

## 口试收尾怎么答

- **优化器。** Adam 用一、二阶梯度矩调整每个参数的步长。AdamW 把参数衰减从自适应梯度更新中拆开。若已有针对任务调过的 SGD + momentum 基线，比较同等训练预算下的验证表现、收敛速度和优化器状态占用再决定。 [AdamW 论文](https://arxiv.org/abs/1711.05101)
- **训练并行。** DP 在不同 worker 处理数据分片并同步梯度。TP 在层内切张量，频繁通信适合高带宽互连。PP 按层分 stage，用 microbatch 并行流转，代价包括流水线空泡和跨 stage 传输。选型前先定位瓶颈是单卡内存、层内计算还是通信。 [Megatron-LM 并行训练论文](https://arxiv.org/abs/2104.04473)
- **项目自测。** 用全量前向对照逐 token 与分块推理，改变未来 token 时确认更早位置输出不变。用自己的多轮系统讲清超预算时如何截断或提取历史证据，以及用什么测试区分遮罩错误和过长输入后的质量下降。 [09 · 手写 Sigmoid、Softmax 与 Attention](09-handwrite-sigmoid-softmax-attention.md)

上一题见 [20 · Applied Scientist / MLE 项目深挖](20-ml-project-deep-dive.md)。
