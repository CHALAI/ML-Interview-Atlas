# Transformers · From Attention to Inference and Post-Training

[Study guide](README.md) · [简体中文](../../study/03-transformers.md)

Start with a tiny array you can check by hand, then carry the same checks into multi-head attention, caching, and training. Work through Sections 1–3 in order. Add Sections 4–5 when preparing for fine-tuning or research interviews. On your first pass, do one exercise per section and save the extensions for a second pass.

## 1. Implement the numerical primitives

**Core →** [Amazon · Implement sigmoid, softmax, and attention](../amazon/09-handwrite-sigmoid-softmax-attention.md). Settle the axes and mask convention, then write stable NumPy implementations. Continue with [TikTok · Self-attention and binary cross-entropy](../tiktok/01-self-attention-and-cross-entropy.md) to derive mean BCE from a Bernoulli likelihood. Save its multi-head and decoder extensions for Section 2.

**Try it from memory.** Calculate `softmax([1001, 1000])` and the mean BCE for logits `[-1000, 0, 1000]` with labels `[1, 0, 1]`. Estimate each result before running your code. Check whether adding 9000 to both softmax inputs changes the probabilities.

<details>
<summary>Check your result</summary>

Softmax gives about `[0.7311, 0.2689]` and stays the same after the shift. The three BCE terms are approximately `[1000, ln(2), 0]` and the mean is about `333.5644`. Evaluate `max(z, 0) - y*z + log1p(exp(-abs(z)))` directly on logits to avoid `inf` or `NaN` on extreme inputs.

</details>

## 2. Add heads and masks to the same attention function

**Core →** [Apple · Transformer multi-head attention and masks](../apple/07-transformer-attention-masks.md). Draw `[B,T,C] → [B,H,T,d] → [B,H,T,T] → [B,T,C]` and label the key axis where softmax runs. Apple's example uses `True` for blocked positions. The TikTok and Amazon examples above use `True` for visible positions. Translate the mask convention when changing interfaces. **Extension.** Put the attention function into a decoder block with residual connections, normalization, and an FFN.

**Try it from memory.** Use one head and three positions, with zero unmasked scores and scalar V values `[9, 2, 6]`. Key 0 is left padding. Apply a causal mask as well. Write down the visible keys and the output for each query. Change the final V from 6 to 10 and predict which outputs change. Use zero output for fully masked rows.

<details>
<summary>Check your result</summary>

The queries see the empty set, `{1}`, and `{1, 2}`, giving outputs `[0, 2, 4]`. The change gives `[0, 2, 6]`. Perturbing a future token is also a useful causality test for a full model. If downstream code expects zero outputs at every padding query, mask those query outputs separately.

</details>

## 3. Turn a full pass into incremental inference

**Core →** [Amazon · Multi-head attention, the KV cache, and GQA](../amazon/04-multi-head-attention-kv-cache.md). Feed the same sequence through a full pass, token-by-token decoding, and chunked decoding. Append to the cache on the sequence axis and preserve absolute positions. **Extension →** [Amazon · Transformers and attention deep dive](../amazon/21-transformer-attention-deep-dive.md). Use your implementation to explain RoPE position indices, GQA cache savings, and the intermediate memory that FlashAttention saves.

**Try it from memory.** Each request has three cached tokens and receives a new chunk of two. List the visible keys for each new query. With two equal-length requests, eight query heads, two KV heads, head width four, and BF16 storage, calculate the bytes needed for K and V in one layer after the chunk. Then compare the chunked outputs elementwise with one forward pass over all five tokens.

<details>
<summary>Check your result</summary>

The absolute query positions are 3 and 4, with visible keys `{0,1,2,3}` and `{0,1,2,3,4}`. Query heads 0–3 share KV head 0 and heads 4–7 share KV head 1. The cache uses `2 × 2 × 2 × 5 × 4 × 2 = 320` bytes for K and V together. MHA with eight KV heads takes 1280 bytes. With dropout disabled and identical parameters and positions, the two forward passes agree within floating-point tolerance.

</details>

## 4. Track which weights change during fine-tuning

**Core →** [Amazon · LoRA and PEFT variants](../amazon/26-lora-and-peft-variants.md). Test initialization, gradients, and merged outputs on one linear layer. **Extension.** Compare full fine-tuning, LoRA, and QLoRA using the same hardware and evaluation set. Record trainable parameter count, peak memory, and task metrics separately.

**Try it from memory.** A linear layer has a `[2048,4096]` weight matrix. Use LoRA rank 16 and `α=24`. Write down A and B's shapes, their parameter count, and the scaling factor. On a smaller PyTorch layer, initialize B to zero and check the first forward and backward passes.

<details>
<summary>Check your result</summary>

A is `[16,4096]` and B is `[2048,16]`, giving 98,304 trainable weights, about 1.17% of the original matrix. The multiplier `α/r` is 1.5. The adapter initially adds zero, so the full layer matches the base model on the first forward pass. A has zero gradient on the first backward pass. B can receive a gradient with nondegenerate inputs and loss. The base model stays frozen.

</details>

## 5. Connect rewards, advantages, and the training objective

**Core →** [Amazon · GRPO notebook exercise](../amazon/05-grpo-notebook-exercise.md). Reduce valid step scores to a reward per completion, then normalize across completions for the same prompt. **Extension →** [Amazon · PPO, GRPO, and GSPO in RLHF](../amazon/27-rlhf-ppo-grpo-gspo.md). Compare token and sequence clipping on the same batch, and explain what the rollout policy and the reference policy each do.

**Try it from memory.** In this exercise, a completion's reward is the sum of valid step scores. Two prompts each have two completions, with valid scores `[1,0] / [3]` and `[2,3] / [5]`, respectively. Pad each completion to length three with 99 and use a validity mask when summing. Compute the advantages using population standard deviation plus `ε>0` in the denominator. Add 10 to each completion's total reward for the first prompt and repeat.

<details>
<summary>Check your result</summary>

The rewards are `[1,3]` and `[5,5]`. The first group's advantages are `[-1,1]/(1+ε)` before and after the shift. The second group's advantages are `[0,0]`. The padding value of 99 contributes to neither the sum nor normalization. If you switch to averaging valid step scores, recompute the rewards and advantages.

</details>
