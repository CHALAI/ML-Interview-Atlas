# Amazon 面试备考 · 09 手写 Sigmoid、Softmax 与 Attention

[同类练习与自测](../study/03-transformers.md#1-先写数值运算)

**RS · Medium · 电面**。材料为 2026-07-20 的单次记录。这三道小题穿插在项目深挖里。练习时用 NumPy 一次写出三个函数，并能边写边说清归一化轴、矩阵形状和数值稳定性。

## 三个原语

- **Sigmoid** 逐元素计算。对 `x ≥ 0` 用 `1 / (1 + exp(-x))`，对 `x < 0` 用 `exp(x) / (1 + exp(x))`。两支共用 `exp(-abs(x))`，指数的输入永远不大于 0。
- **Softmax** 沿指定轴归一化。每行先减最大值，所有概率保持不变，同时最大的指数项变成 1。练习允许用 `-inf` 表示遮挡，其余 logits 为有限值。一行全部遮挡时约定输出全零。
- **Attention** 的输入是有限浮点张量 `Q[B,Lq,d_k]`、`K[B,Lk,d_k]`、`V[B,Lk,d_v]`。乘出分数 `[B,Lq,Lk]`，除以 `sqrt(d_k)`。softmax 沿最后一个轴，得到每个 query 对各个 key 的权重，再乘 V 得到 `[B,Lq,d_v]`。遮罩在 softmax 之前作用，`True` 表示该 key 可见。按样本不同的 key 掩码要从 `[B,Lk]` 扩成 `[B,1,Lk]`，再广播到 query 轴。

```python
import numpy as np


def sigmoid(x):
    x = np.asarray(x, dtype=np.float64)
    exp_small = np.exp(-np.abs(x))
    return np.where(x >= 0, 1.0, exp_small) / (1.0 + exp_small)


def softmax(logits, axis=-1):
    logits = np.asarray(logits, dtype=np.float64)
    peak = logits.max(axis=axis, keepdims=True)
    # 全遮挡行减 0，避免计算 -inf - (-inf)。
    peak = np.where(np.isneginf(peak), 0.0, peak)
    # 极端有限值减去最大值时，差值可能溢出为 -inf，对应权重 0。
    with np.errstate(over="ignore"):
        shifted = logits - peak
    weights = np.exp(shifted)
    totals = weights.sum(axis=axis, keepdims=True)
    return np.divide(weights, totals, out=np.zeros_like(weights), where=totals > 0)


def attention(q, k, v, visible=None):
    scores = (q @ k.swapaxes(-1, -2)) / np.sqrt(q.shape[-1])
    if visible is not None:
        scores = np.where(visible, scores, -np.inf)
    return softmax(scores) @ v


with np.errstate(over="raise", invalid="raise", divide="raise"):
    np.testing.assert_allclose(sigmoid([-1_000, 0, 1_000]), [0, 0.5, 1])
    logits = np.array([[1_000, 1_000], [-1_001, -1_000]])
    np.testing.assert_allclose(softmax(logits).sum(axis=-1), [1, 1])
    np.testing.assert_allclose(softmax(logits), softmax(logits + 9_000))
    np.testing.assert_array_equal(softmax([-1.7e308, 1.7e308]), [0.0, 1.0])

    q = np.array([[[1.0, 0.0], [0.0, 1.0]]])
    k = np.array([[[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]])
    v = np.array([[[2.0], [100.0], [200.0]]])
    visible = np.array([[True, False, False], [False, False, False]])
    np.testing.assert_array_equal(attention(q, k, v, visible), [[[2.0], [0.0]]])

    batch_q, batch_k = np.zeros((2, 2, 1)), np.zeros((2, 3, 1))
    batch_v = np.arange(6, dtype=float).reshape(2, 3, 1)
    valid_keys = np.array([[True, True, False], [False, False, True]])
    np.testing.assert_allclose(
        attention(batch_q, batch_k, batch_v, valid_keys[:, None, :]),
        [[[0.5], [0.5]], [[5.0], [5.0]]],
    )
```

**为什么除以 `sqrt(d_k)`？** 若 Q、K 的分量独立且均值为 0、方差为 1，点积的方差随 `d_k` 增长。按标准差缩放可让分数在维度变大时保持合适的量级，减少 softmax 过早饱和。面试自测可先和 SciPy 的 `expit`、`softmax` 对照，再用不同的 `Lq` 和 `Lk` 检查注意力的乘法方向。

上一题见 [08 · Bootstrap 均值与置信区间](08-bootstrap-mean-confidence-interval.md)。缓存和分组多头的追问见 [04 · 多头注意力、KV Cache 与 GQA](04-multi-head-attention-kv-cache.md)。
