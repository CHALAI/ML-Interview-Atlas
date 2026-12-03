# Amazon Interview Prep · 09 Implement Sigmoid, Softmax, and Attention from Scratch

[Related practice and self-checks](../study/03-transformers.md#1-implement-the-numerical-primitives)

**RS · Medium · Phone screen.** A single report dated July 20, 2026 describes three short exercises interleaved with a project deep dive. Practice writing all three functions in NumPy and explaining the normalization axis, matrix shapes, and numerical stability as you go.

## Three primitives

- **Sigmoid** operates elementwise. Use `1 / (1 + exp(-x))` when `x ≥ 0` and `exp(x) / (1 + exp(x))` when `x < 0`. The two branches share `exp(-abs(x))`, whose exponent is always at or below zero.
- **Softmax** normalizes along the specified axis. Subtract each row's maximum to preserve every probability while making the largest exponential term equal to 1. In this exercise, `-inf` denotes a mask and all other logits are finite. Define a fully masked row to return all zeros.
- **Attention** takes finite floating-point tensors `Q[B,Lq,d_k]`, `K[B,Lk,d_k]`, and `V[B,Lk,d_v]`. Multiply Q by transposed K to obtain scores of shape `[B,Lq,Lk]` and divide by `sqrt(d_k)`. Apply softmax along the last axis to get weights over the keys for each query. Then multiply by V to obtain `[B,Lq,d_v]`. Apply the mask before softmax. An entry of `True` means the key is visible. Expand a per-example key mask from `[B,Lk]` to `[B,1,Lk]` before broadcasting it across the query axis.

```python
import numpy as np


def sigmoid(x):
    x = np.asarray(x, dtype=np.float64)
    exp_small = np.exp(-np.abs(x))
    return np.where(x >= 0, 1.0, exp_small) / (1.0 + exp_small)


def softmax(logits, axis=-1):
    logits = np.asarray(logits, dtype=np.float64)
    peak = logits.max(axis=axis, keepdims=True)
    # Subtract zero for fully masked rows to avoid computing -inf - (-inf).
    peak = np.where(np.isneginf(peak), 0.0, peak)
    # Subtracting the maximum from an extreme finite value can overflow to -inf, giving a weight of zero.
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

**Why divide by `sqrt(d_k)`?** If the components of Q and K are independent, with mean 0 and variance 1, the variance of their dot product grows with `d_k`. Scaling by the standard deviation keeps scores at a suitable scale as the dimension increases and reduces premature softmax saturation. To test your implementation during practice, compare it with SciPy's `expit` and `softmax`. Then choose different values for `Lq` and `Lk` to check the direction of the attention matrix multiplications.

Previous exercise → [08 · Bootstrapping a Confidence Interval for the Mean](08-bootstrap-mean-confidence-interval.md). For the cache and grouped-query follow-ups, see [04 · Multi-Head Attention, the KV Cache, and GQA](04-multi-head-attention-kv-cache.md).
