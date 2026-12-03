# Amazon 面试备考 · 27 RLHF 中的 PPO、GRPO 与 GSPO

[同类练习与自测](../study/03-transformers.md#5-把奖励优势和训练目标连起来)

**技术口试与白板练习 · RS / MLE · Hard**。一则记录（2026-03-29）提到 PPO、GRPO 和 GSPO。练习先说明奖励给谁，再用同一批 log-ratio 手算不同裁剪粒度下的目标值。

## 白板推导

- **PPO 的比值。** 对采样回答的第 t 个 token，令 `Δₜ = log πθ(yₜ ∣ x,y<ₜ) − log πold(yₜ ∣ x,y<ₜ)`，`ρₜ = exp(Δₜ)`。最大化 `E[min(ρₜAₜ, clip(ρₜ, 1−ε, 1+ε)Aₜ)]`，实现 loss 时取负号。正优势时超过上界的增益被截断，负优势时低于下界的增益被截断。共享参数仍能把其他样本的比值推远，实际要监测 KL 与有效裁剪率。PPO 常用 value model 和 GAE 从各步回报估计 `Aₜ`。 [PPO 原论文 §3](https://arxiv.org/pdf/1707.06347#page=3) · [DeepSeekMath §4.1.1](https://arxiv.org/html/2402.03300#S4.SS1.SSS1)
- **旧策略和参考策略。** `πold` 是生成这一批 rollout 的行为策略，提供裁剪比值的分母。`πref` 是单独选定的锚点，常从 SFT checkpoint 初始化。InstructGPT 用相对该锚点的逐 token log-ratio 塑形奖励，DeepSeekMath 的 GRPO 把参考 KL 直接加进目标。`β` 依奖励量级和可接受漂移调，用留出任务质量、KL 和输出长度联看。 [InstructGPT §3.5](https://arxiv.org/pdf/2203.02155#page=9) · [DeepSeekMath 式 2–4](https://arxiv.org/html/2402.03300#S4.SS1.SSS1)
- **GRPO 的优势。** 同一 prompt 采样 `G` 条回答，按组对奖励做 `Aᵢ = (Rᵢ−mean(R))/(std(R)+δ)`，`δ` 为数值稳定项。结果监督版让同一回答的有效 token 共用 `Aᵢ`，仍用各自的 `ρₜ` 走 PPO 式裁剪。省下 critic 的资源，代价是多条采样和组内估计噪声。全组同分时，奖励驱动的优势为零。优先看同分组比例和长度分桶结果，再决定调整题目难度、采样数或奖励。 [DeepSeekMath §4.1.2–4.1.3](https://arxiv.org/html/2402.03300#S4.SS1.SSS2) · [05 · GRPO Notebook 练习](05-grpo-notebook-exercise.md)
- **GSPO 的粒度。** Qwen 团队仍用组内优势，将比值改成 `sᵢ = exp(sum(Δᵢₜ)/Tᵢ)`，即有效 token 比值的几何平均。它是整条序列似然比的 `1/Tᵢ` 次方，用同一个 `sᵢ` 对回答做一次裁剪。论文为突出比较，在展示的目标中省略参考 KL。若实现加这一项，单独报配置。原论文在其 MoE 实验中报告稳定性改善。遇到长回答或引擎差异导致 token 级比值波动时，可在同一 rollout 预算下比较两法，按长度检查裁剪、质量和有效更新。 [GSPO 原论文 §2、§4–5](https://arxiv.org/html/2507.18071v2)

## NumPy 自测 · 同一批 log-ratio，裁剪粒度有何差别？

给两个回答优势 `+1, −1`，有效 token 比值分别为 `[1.69, 1.0]`、`[0.49, 1.0]`。两条回答的 GSPO 比值是 1.3 和 0.7。取 `ε = 0.2`，手算最大化的策略项应分别为 GRPO 的 0.10 和 GSPO 的 0.20。掩码仅标记有效回答 token。练习用同一阈值观察粒度差异，实际训练分别调两个目标的裁剪范围。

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
# 每条回答只有一个有效 token 时，两种粒度一致。
single = np.log(ratios[:, :1])
term_by_token, term_by_sequence = policy_terms(
    single, np.array([1.0, -1.0]), np.ones_like(single, dtype=bool)
)
np.testing.assert_allclose(term_by_token, term_by_sequence)
```

## 90 秒讲一条训练链路

1. **采样与版本。** 推理副本从同一策略版本给每个 prompt 采 `G` 条回答，记录有效 token、行为策略的 logprob、权重版本与采样配置。训练侧在该批上做少量更新，再同步新权重并重采，使样本保持接近当前策略。异步时明确允许的版本滞后，超出阈值重采。排查时先让两端用同一权重、token 序列和概率口径核对 logprob，明确 temperature 或 top-p 变换在哪一步应用。如果尚未进行第一次优化更新，已出现很多远离 1 的比值，先核对采样版本、概率定义和 mask 对齐，再判断裁剪尺度。 [PPO 原论文 §5](https://arxiv.org/pdf/1707.06347#page=5) · [GSPO §5.4](https://arxiv.org/html/2507.18071v2#S5.SS4)
2. **奖励与验收。** 开放任务可以用同一 prompt 的人工成对偏好训练奖励模型，目标为 `−log σ(score(优选)−score(劣选))`。可判定的小任务优先试独立验证器。例如整数加法先解析答案再计算对错，格式、正确性与长度分别记录。用格式正确但算错的样本检查奖励捷径。训练中把 reward 趋势和独立留出集通过率对照，按输出长度看通过率，并抽检高分样本。若分数上涨但通过率或人工质量下降，暂停扩训并排查评分规则和数据分布。 [InstructGPT 奖励模型](https://arxiv.org/pdf/2203.02155#page=8)
3. **资源与排查。** `G=8` 且平均每条生成 2,000 token 时，每个 prompt 约需生成 16,000 token，输入 prefill、打分和反向另计。Rollout 副本看 KV 内存、队列与生成 token/s，训练侧按显存选参数分片或张量并行，MoE 额外查专家 all-to-all。把生成、评分和更新耗时分开量，确认瓶颈后再调 `G`、长度上限和同步频率。 [24 · FAR 读论文与技术讨论](24-paper-read-deepseek-v3.md)

上一题见 [26 · LoRA 与 PEFT 变体](26-lora-and-peft-variants.md)。
