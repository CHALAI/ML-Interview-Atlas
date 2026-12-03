# Amazon 面试备考 · 05 GRPO Notebook 练习

[同类练习与自测](../study/03-transformers.md#5-把奖励优势和训练目标连起来)

**RS · 现场编码**。材料是 2026-09-26 的一则 AGI Applied Scientist 面试记录，提到用 NumPy 处理过程奖励与 `shape reward`。题面没有给出后者的定义或函数签名。先问分数属于整条回答、一步还是一个 token，并确认 `shape` 指格式约束还是对已有奖励做调整。

## 先写出一个可验证的奖励

同一 prompt 采样 `G` 条回答，一批有 `B` 个 prompt。以下练习用三个分数组成每条回答的奖励 `R[b, g]`。

- **结果分 `correct`。** 用答案校验器给 0 或 1。
- **过程分 `step_scores`。** 例如检查每一步算术变换是否成立，有效步骤给 0 或 1。对实际出现的步骤取平均。错误步骤计 0 并参与分母，padding 不参与。没有有效步骤时过程分为 0。
- **格式分 `format_ok`。** 练习约定输出必须是可解析的 JSON，且只有一个整数类型的 `answer` 字段。用 schema 校验给 0 或 1。结果分、过程均分和格式分分别乘 `1.0`、`0.2` 和 `0.1`，让格式正确的错答案无法拿到比答对更高的总分。

## 用 NumPy 计算组内优势

沿 completion 轴减均值、除以总体标准差加 `epsilon`。有两个 prompt 时各算一组。组内分数都相同（包括只有一条回答）时，优势为 0。Sequence-level baseline 把同一个优势赋给该回答的有效 token。

```python
import numpy as np


def completion_rewards(correct, step_scores, valid_steps, format_ok):
    """correct、format_ok 为 [B, G]，步骤分数和布尔掩码为 [B, G, S]。"""
    counts = valid_steps.sum(axis=-1)
    totals = np.where(valid_steps, step_scores, 0.0).sum(axis=-1)
    process = np.divide(
        totals, counts, out=np.zeros_like(totals), where=counts > 0
    )
    return np.asarray(correct, dtype=float) + 0.2 * process + 0.1 * format_ok


def group_advantages(rewards, epsilon=1e-8):
    rewards = np.asarray(rewards, dtype=float)
    if rewards.ndim != 2 or rewards.shape[1] == 0 or epsilon <= 0:
        raise ValueError("expected [B, G] rewards with G >= 1 and epsilon > 0")
    # 先减公共偏移，避免常数组在求均值时引入舍入误差。
    shifted = rewards - rewards[:, :1]
    centered = shifted - shifted.mean(axis=1, keepdims=True)
    return centered / (shifted.std(axis=1, ddof=0, keepdims=True) + epsilon)


steps = np.array([[[1, 1, np.nan], [1, 0, np.nan]],
                  [[0, 0, np.nan], [np.nan, np.nan, np.nan]]])
rewards = completion_rewards(
    correct=np.array([[1, 0], [1, 0]]),
    step_scores=steps,
    valid_steps=~np.isnan(steps),
    format_ok=np.array([[1, 1], [0, 1]]),
)
np.testing.assert_allclose(rewards, [[1.3, 0.2], [1.0, 0.1]])
np.testing.assert_allclose(group_advantages(rewards), [[1, -1], [1, -1]])
shifted_groups = group_advantages([[0, 1], [10, 11]])
np.testing.assert_allclose(shifted_groups[0], shifted_groups[1])
np.testing.assert_array_equal(group_advantages([[1.1, 1.1, 1.1]]), [[0, 0, 0]])
np.testing.assert_array_equal(group_advantages([[5], [9]]), [[0], [0]])

answer_mask = np.array([[[True, True, False], [True, False, False]]])
answer_advantage = group_advantages([[1, 0]])
token_advantage = np.where(answer_mask, answer_advantage[..., None], 0.0)
np.testing.assert_allclose(token_advantage, [[[1, 1, 0], [-1, 0, 0]]])
```

**追问 · 怎样把过程奖励分配到 token？** 上面的过程分先汇总到整条回答。若要求对不同 token 做信用分配，可在每个步骤末尾给分。DeepSeekMath 的过程监督版本把同一 prompt 下各回答的有效步骤分数放在一起标准化，再把当前位置及之后的步骤分数相加，作为该 token 的优势。实现时可以先把分数写到对应步骤末尾的 token 位置，再做反向累加。实际损失只归约模型生成的有效位置，prompt 和 padding 都排除在分母之外。采样策略的概率比、裁剪及参考 KL 见算法对照。 [DeepSeekMath §4.1.2–4.1.3](https://arxiv.org/html/2402.03300#S4.SS1.SSS2) · [27 · PPO、GRPO 与 GSPO](27-rlhf-ppo-grpo-gspo.md)

上一题见 [04 · 多头注意力、KV Cache 与 GQA](04-multi-head-attention-kv-cache.md)。
