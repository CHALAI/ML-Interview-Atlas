# TikTok Interview Practice · 01 Self-Attention and Binary Cross-Entropy

[Related practice and self-checks](../study/03-transformers.md#1-implement-the-numerical-primitives)

**MLE / RS · Hard.** The practice material rates the frequency as Medium, with the latest report dated 2026-10-15. The problem appeared in phone screens and onsite coding rounds. Start by implementing scaled dot-product attention and BCE, then reuse the attention function for multi-head attention and a decoder block.

**Problem.** Given floating-point tensors `Q[B,Tq,d_k]`, `K[B,Tk,d_k]`, and `V[B,Tk,d_v]` and an optional Boolean mask, return the weighted values with shape `[B,Tq,d_v]`. The multi-head version adds a head axis between the batch and sequence axes. Separately, given binary classification logits and labels of shape `[B]`, compute the mean BCE.

## Two Formulas to Explain at the Whiteboard

- **Attention.** Compute `Q @ Kᵀ / sqrt(d_k)` to score each query against all keys, apply softmax along the key axis, and use the resulting weights to combine the values in `V`. If the components of `Q` and `K` are approximately independent with mean 0 and variance 1, the dot product has variance about `d_k`. Dividing by `sqrt(d_k)` stabilizes the scale of the scores and makes softmax less likely to saturate at initialization. After splitting into heads, `Q`, `K`, and `V` have shape `[B,H,T,d_k]` and the scores have shape `[B,H,T,T]`. [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- **BCE.** Let `p = sigmoid(z)`. The Bernoulli likelihood for a label `y ∈ {0,1}` is `p^y (1-p)^(1-y)`. Take the negative log to get `−y log(p) − (1−y) log(1−p)`, then average over the batch. Computing the probability directly before taking the log can produce a probability of 0 or 1 for extreme logits. Rewrite the loss as `softplus(z) − y·z`, which can be evaluated as `max(z,0) − y·z + log1p(exp(−abs(z)))`. For a confident wrong prediction, the loss is about `abs(z)`. For a confident correct prediction, it approaches zero. [PyTorch BCEWithLogitsLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html)

## NumPy Implementation

The example uses nonempty, finite inputs. `mask=True` means that the query can attend to the key. A causal mask of shape `[T,T]` broadcasts directly across heads. Expand a batch-specific key mask to `[B,1,1,T]`. A fully masked row has zero weight by convention. This minimal decoder-only Post-LN implementation omits dropout, linear layer biases, and trainable LayerNorm affine parameters.

```python
import numpy as np


def self_attention(q, k, v, mask=None):
    # q and k share their last dimension. k and v share their sequence length.
    scores = (q @ np.swapaxes(k, -1, -2)) / np.sqrt(q.shape[-1])
    if mask is not None:
        scores = np.where(mask, scores, -np.inf)

    row_max = scores.max(axis=-1, keepdims=True)
    shifted = scores - np.where(np.isfinite(row_max), row_max, 0.0)
    weights = np.exp(shifted)
    # Each row with a visible key has at least one exp(0)=1. Fully masked rows stay zero.
    weights /= np.maximum(weights.sum(axis=-1, keepdims=True), 1.0)
    return weights @ v


def binary_cross_entropy(logits, labels):
    z = np.asarray(logits, dtype=np.float64)
    y = np.asarray(labels, dtype=np.float64)
    if z.ndim != 1 or y.shape != z.shape or not z.size:
        raise ValueError("expected nonempty logits and labels of shape [B]")
    losses = np.maximum(z, 0) - y * z + np.log1p(np.exp(-np.abs(z)))
    return float(losses.mean())


def multi_head_attention(x, qkv_weight, out_weight, heads, mask=None):
    batch, steps, width = x.shape
    if heads <= 0 or width % heads:
        raise ValueError("hidden size must be divisible by the number of heads")

    # qkv_weight has shape [C,3C] and out_weight has shape [C,C].
    packed = (x @ qkv_weight).reshape(batch, steps, 3, heads, width // heads)
    q, k, v = packed.transpose(2, 0, 3, 1, 4)
    context = self_attention(q, k, v, mask)
    merged = context.transpose(0, 2, 1, 3).reshape(batch, steps, width)
    return merged @ out_weight


def layer_norm(x):
    centered = x - x.mean(axis=-1, keepdims=True)
    variance = (centered ** 2).mean(axis=-1, keepdims=True)
    return centered / np.sqrt(variance + 1e-5)


def decoder_block(x, qkv_weight, out_weight, ff_in, ff_out, heads):
    causal = np.tri(x.shape[1], dtype=bool)
    attended = layer_norm(x + multi_head_attention(x, qkv_weight, out_weight, heads, causal))
    # The FFN shares parameters across positions, expanding C to C_ff and back to C.
    expanded = np.maximum(attended @ ff_in, 0.0)
    return layer_norm(attended + expanded @ ff_out)


rng = np.random.default_rng(0)
x = rng.normal(size=(2, 4, 8))
params = (rng.normal(size=(8, 24)), rng.normal(size=(8, 8)),
          rng.normal(size=(8, 16)), rng.normal(size=(16, 8)))
decoded = decoder_block(x, *params, heads=2)
assert decoded.shape == x.shape

changed = x.copy()
changed[:, -1] += 10
np.testing.assert_allclose(decoded[:, :-1], decoder_block(changed, *params, heads=2)[:, :-1])
assert np.count_nonzero(self_attention(x, x, x, np.zeros((4, 4), dtype=bool))) == 0
q = np.zeros((1, 1, 2))
k = np.zeros((1, 2, 2))
v = np.array([[[2.0], [8.0]]])
np.testing.assert_allclose(self_attention(q, k, v), [[[5.0]]])
np.testing.assert_allclose(self_attention(q, k, v, [[True, False]]), [[[2.0]]])
assert np.isclose(binary_cross_entropy([0.0], [1]), np.log(2))
assert binary_cross_entropy([-1000, 1000], [1, 0]) == 1000.0
```

**FFN follow-up.** Attention transfers information between tokens. The FFN applies a nonlinear feature transformation to each token independently, using shared parameters. The attention scores and weights take `O(BHT²)` space. The core computation for equal-length self-attention takes `O(BHT²d_k)` time, with separate costs for the projections and FFN. In practice, allow 25 minutes for multi-head attention and 30 minutes for the full decoder block. Agree on the tensor axes and the Boolean mask convention first, then change a future token to test causality.
