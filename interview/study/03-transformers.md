# Transformer · 从注意力到推理与后训练

[学习路线](README.md) · [English](../en/study/03-transformers.md)

从第 1 节开始，用一个小数组算出答案，再把同样的检查带到多头、缓存和训练。第 1–3 节按顺序练。准备微调或研究面试时，再练第 4–5 节。第一遍每节只做一项自测，进阶题留给下一遍。

## 1. 先写数值运算

**主练 →** [Amazon · 手写 sigmoid、softmax 和注意力](../amazon/09-handwrite-sigmoid-softmax-attention.md)。先约定各轴和掩码，再用 NumPy 写稳定计算。接着用 [TikTok · 手写自注意力和二元交叉熵](../tiktok/01-self-attention-and-cross-entropy.md)从 Bernoulli 似然推导 BCE，最后在批内取平均。把多头和 decoder 部分留到第 2 节。

**合上笔记做。** 求 `softmax([1001, 1000])`，再求 logits 为 `[-1000, 0, 1000]`、标签为 `[1, 0, 1]` 的平均 BCE。先估结果，再运行代码。额外检查把 softmax 两个输入都加 9000 后，概率是否一样。

<details>
<summary>核对结果</summary>

Softmax 约为 `[0.7311, 0.2689]`，加常数后相同。三项 BCE 约为 `[1000, ln(2), 0]`，均值约为 `333.5644`。对 logits 直接用 `max(z, 0) - y*z + log1p(exp(-abs(z)))` 可避免极端输入产生 `inf` 或 `NaN`。

</details>

## 2. 给同一段注意力加多头和掩码

**主练 →** [Apple · Transformer 多头注意力与掩码](../apple/07-transformer-attention-masks.md)。先画 `[B,T,C] → [B,H,T,d] → [B,H,T,T] → [B,T,C]`，标出 softmax 沿 key 轴。Apple 示例用 `True` 表示屏蔽，TikTok 和 Amazon 上一节的示例用 `True` 表示可见。接口换了就先统一约定。**进阶**把第 1 节的注意力放进 decoder，补上残差、归一化和 FFN。

**合上笔记做。** 设一个头、三个位置，未加掩码的分数都为零，标量 V 依次为 `[9, 2, 6]`。第 0 个 key 是左侧 padding，同时应用因果掩码。逐行写出可见 key 和输出，再把最后一个 V 从 6 改成 10，看看哪些输出会变。约定完全屏蔽的行输出零。

<details>
<summary>核对结果</summary>

三个 query 的可见 key 依次是空集、`{1}`、`{1, 2}`，输出为 `[0, 2, 4]`。修改后为 `[0, 2, 6]`，前两项保持一致。真实模型也可以用修改未来 token 做因果性测试。若下游要求所有 padding query 的输出为零，还需要单独屏蔽这些输出。

</details>

## 3. 把整段前向改成增量推理

**主练 →** [Amazon · 多头注意力、KV 缓存与 GQA](../amazon/04-multi-head-attention-kv-cache.md)。用同一组输入对比整段前向、逐 token 和分块前向。沿序列轴追加 K 和 V，保留原来的绝对位置。**进阶 →** [Amazon · Transformer 与注意力口试](../amazon/21-transformer-attention-deep-dive.md)。用这次实现解释 RoPE 的位置索引、GQA 减少的缓存，以及 FlashAttention 节省的中间显存。

**合上笔记做。** 每条请求缓存了 3 个 token，本次再送 2 个。写出两行因果掩码的可见集合。若有 2 条等长请求、8 个 query 头、2 个 KV 头、每头宽度 4，以 BF16 存储，算出处理此块后单层 K 和 V 缓存有多少字节。然后把输出和一次性处理 5 个 token 的结果逐元素比较。

<details>
<summary>核对结果</summary>

新 query 的绝对位置是 3 和 4，可见 key 为 `{0,1,2,3}` 与 `{0,1,2,3,4}`。query 头 0–3 共享 KV 头 0，4–7 共享 KV 头 1。K 和 V 的缓存共占 `2 × 2 × 2 × 5 × 4 × 2 = 320` 字节。若换成 8 个 KV 头的 MHA，则是 1280 字节。关掉 dropout、使用相同参数和位置时，两种前向的输出应该在浮点误差内一致。

</details>

## 4. 微调时追踪哪些权重在变

**主练 →** [Amazon · LoRA 与 PEFT 变体](../amazon/26-lora-and-peft-variants.md)。先在一个线性层上测试初始化、梯度和合并后的输出。**进阶**在同一硬件与评估集上比较全量微调、LoRA 和 QLoRA，分别记录可训练参数量、峰值显存与任务指标。

**合上笔记做。** 线性层的权重是 `[2048,4096]`，LoRA 的秩取 16、`α=24`。写出 A、B 的形状、参数量和缩放系数。用一个更小的 PyTorch 线性层复现，在 B 初始化为零时检查第一次前向和反传。

<details>
<summary>核对结果</summary>

A 为 `[16,4096]`，B 为 `[2048,16]`，共有 98,304 个可训练权重，约为原权重矩阵的 1.17%。`α/r=1.5`。初始适配器的增量为零，第一次前向与基模型一致。第一次反传时 A 的梯度为零，B 在非退化输入与损失下可以获得梯度。基模型参数保持冻结。

</details>

## 5. 把奖励、优势和训练目标连起来

**主练 →** [Amazon · GRPO Notebook 练习](../amazon/05-grpo-notebook-exercise.md)。从有效步骤得到每条回答的分数，再按同一个 prompt 的候选回答归一化。**进阶 →** [Amazon · RLHF 中的 PPO、GRPO 与 GSPO](../amazon/27-rlhf-ppo-grpo-gspo.md)。在同一批样本上比较 token 和序列级裁剪，说明采样用的旧策略与约束漂移的参考策略各起什么作用。

**合上笔记做。** 本练习规定回答的奖励是有效步骤分数之和。两个 prompt 各有两条回答，有效分数分别为 `[1,0] / [3]` 和 `[2,3] / [5]`。每条回答以 99 补到长度 3，只按有效性掩码求和。用总体标准差加 `ε>0` 做分母，算出每组优势。再把第一个 prompt 下每条回答的总奖励都加 10，重复计算。

<details>
<summary>核对结果</summary>

两组总奖励为 `[1,3]`、`[5,5]`。第一组优势为 `[-1,1]/(1+ε)`，加 10 后一样。第二组为 `[0,0]`。99 的填充值不参与求和或归一化。换成按有效步骤求平均时，应重新计算奖励和优势。

</details>
