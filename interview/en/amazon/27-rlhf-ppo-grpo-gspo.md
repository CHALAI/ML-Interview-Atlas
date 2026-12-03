# Amazon Interview Prep · 27 PPO, GRPO, and GSPO in RLHF

[Related practice and self-checks](../study/03-transformers.md#5-connect-rewards-advantages-and-the-training-objective)

**Technical interview and whiteboard exercise · RS / MLE · Hard**. An interview report dated 2026-03-29 mentions PPO, GRPO, and GSPO. This exercise starts by identifying which outputs receive rewards, then uses one batch of log ratios to calculate objective values by hand at different clipping granularities.

## Whiteboard derivation

- **The PPO ratio.** For token `t` in a sampled response, let `Δₜ = log πθ(yₜ ∣ x,y<ₜ) − log πold(yₜ ∣ x,y<ₜ)` and `ρₜ = exp(Δₜ)`. Maximize `E[min(ρₜAₜ, clip(ρₜ, 1−ε, 1+ε)Aₜ)]`. Negate it to obtain the loss. For a positive advantage, the upper bound caps gains. For a negative advantage, the lower bound caps gains. Shared parameters can still push ratios on other samples farther from 1, so monitor KL and the fraction of terms for which clipping affects the objective. PPO commonly uses a value model and GAE to estimate `Aₜ` from per-step returns. [Original PPO paper §3](https://arxiv.org/pdf/1707.06347#page=3) · [DeepSeekMath §4.1.1](https://arxiv.org/html/2402.03300#S4.SS1.SSS1)
- **The old policy and the reference policy.** `πold` is the behavior policy that generated the current batch of rollouts. It supplies the denominator for the ratio used in clipping. `πref` is a separately chosen anchor, often initialized from the SFT checkpoint. InstructGPT shapes the reward with per-token log ratios relative to that anchor. DeepSeekMath's GRPO incorporates KL to the reference directly in the objective. Tune `β` for the reward scale and acceptable drift while monitoring held-out task quality, KL, and output length together. [InstructGPT §3.5](https://arxiv.org/pdf/2203.02155#page=9) · [DeepSeekMath equations 2–4](https://arxiv.org/html/2402.03300#S4.SS1.SSS1)
- **The GRPO advantage.** Sample `G` responses for the same prompt and normalize the rewards within the group as `Aᵢ = (Rᵢ−mean(R))/(std(R)+δ)`, where `δ` provides numerical stability. With outcome supervision, the valid tokens of one response share `Aᵢ` and each still uses its own `ρₜ` for PPO-style clipping. This saves the resources needed for a critic at the cost of multiple samples and noise in the within-group estimate. If all responses in the group get the same score, the reward-driven advantage is zero. First inspect the fraction of groups with tied scores and metrics by response length, then decide whether to adjust problem difficulty, sample count, or reward. [DeepSeekMath §4.1.2–4.1.3](https://arxiv.org/html/2402.03300#S4.SS1.SSS2) · [05 · GRPO Notebook Exercise](05-grpo-notebook-exercise.md)
- **GSPO's clipping granularity.** The Qwen team keeps the within-group advantage and changes the ratio to `sᵢ = exp(sum(Δᵢₜ)/Tᵢ)`, the geometric mean of valid token ratios. It equals the likelihood ratio for the full sequence raised to the power `1/Tᵢ`. Use that same `sᵢ` to clip the response once. For clarity in the comparison, the paper leaves the reference KL term out of the displayed objective. Report the configuration separately if your implementation includes it. The original paper reports improved stability in its MoE experiments. When long responses or engine differences lead to fluctuating token-level ratios, compare the two methods at the same rollout budget and examine clipping, quality, and effective updates by length. [Original GSPO paper §2, §4–5](https://arxiv.org/html/2507.18071v2)

## NumPy self-check with the same log ratios at different clipping granularities

Give two responses advantages of `+1, −1` and valid token ratios of `[1.69, 1.0]` and `[0.49, 1.0]`, respectively. Their GSPO ratios are 1.3 and 0.7. With `ε = 0.2`, hand calculation gives a policy term to maximize of 0.10 for GRPO and 0.20 for GSPO. The mask marks only valid response tokens. This exercise uses the same threshold to show the effect of clipping granularity. In training, tune the clipping ranges for the two objectives separately.

```python
import numpy as np


def clipped_term(ratio, advantage, epsilon):
    bounded = np.clip(ratio, 1 - epsilon, 1 + epsilon)
    return np.minimum(ratio * advantage, bounded * advantage)


def policy_terms(log_ratio, advantage, valid, epsilon=0.2):
    if log_ratio.ndim != 2 or len(log_ratio) == 0 or valid.shape != log_ratio.shape:
        raise ValueError("expected aligned, nonempty (responses, tokens) arrays")
    if advantage.shape != log_ratio.shape[:1]:
        raise ValueError("expected one advantage per response")
    lengths = valid.sum(axis=1)
    if np.any(lengths == 0):
        raise ValueError("each response needs at least one valid token")
    delta = np.where(valid, log_ratio, 0.0)
    token_terms = clipped_term(np.exp(delta), advantage[:, None], epsilon)
    grpo = (np.where(valid, token_terms, 0.0).sum(axis=1) / lengths).mean()
    sequence_ratio = np.exp(delta.sum(axis=1) / lengths)
    gspo = clipped_term(sequence_ratio, advantage, epsilon).mean()
    return grpo, gspo


ratios = np.array([[1.69, 1.0, np.nan], [0.49, 1.0, np.nan]])
valid = ~np.isnan(ratios)
np.testing.assert_allclose(
    policy_terms(np.log(ratios), np.array([1.0, -1.0]), valid), [0.10, 0.20]
)
# Both granularities agree when each response has only one valid token.
single = np.log(ratios[:, :1])
term_by_token, term_by_sequence = policy_terms(
    single, np.array([1.0, -1.0]), np.ones_like(single, dtype=bool)
)
np.testing.assert_allclose(term_by_token, term_by_sequence)
```

## Explain a training pipeline in 90 seconds

1. **Sampling and versioning.** Inference replicas sample `G` responses per prompt from the same policy version. Record valid tokens, behavior-policy log probabilities, the weight version, and sampling settings. The training side makes a few updates on the batch, then synchronizes the new weights and samples again to keep the data close to the current policy. If sampling is asynchronous, define the allowed version lag and resample when it exceeds the threshold. To debug, first compare log probabilities on both sides using the same weights, token sequences, and probability definition. Identify where temperature or top-p is applied. If many ratios are already far from 1 before the first optimizer update, check sampling versions, probability definitions, and mask alignment before assessing the clipping range. [Original PPO paper §5](https://arxiv.org/pdf/1707.06347#page=5) · [GSPO §5.4](https://arxiv.org/html/2507.18071v2#S5.SS4)
2. **Rewards and validation.** For open-ended tasks, you can train a reward model on pairs of responses to the same prompt ranked by people. The objective is `−log σ(score(preferred)−score(dispreferred))`. For small tasks with mechanically checkable answers, start with an independent verifier. For integer addition, parse the answer and then check its arithmetic. Record formatting, correctness, and length separately. Use correctly formatted but arithmetically incorrect samples to check for reward shortcuts. During training, compare reward trends with the pass rate on an independent held-out set, break down the pass rate by output length, and spot-check high-scoring samples. If scores rise while pass rates or human-rated quality fall, pause the training scale-up and investigate the scoring rules and data distribution. [InstructGPT reward model](https://arxiv.org/pdf/2203.02155#page=8)
3. **Resources and troubleshooting.** With `G=8` and an average of 2,000 generated tokens per response, each prompt requires about 16,000 generated tokens, plus input prefill, scoring, and backpropagation. For rollout replicas, track KV-cache memory, queues, and generated tokens per second. On the training side, choose parameter sharding or tensor parallelism based on GPU memory. For MoE, also check all-to-all communication among experts. Measure generation, scoring, and update time separately. Identify the bottleneck before tuning `G`, the length cap, or synchronization frequency. [24 · FAR Paper Reading and Technical Discussion](24-paper-read-deepseek-v3.md)

See the previous exercise, [26 · LoRA and PEFT Variants](26-lora-and-peft-variants.md).
