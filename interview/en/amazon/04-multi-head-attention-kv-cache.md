# Amazon Interview Prep · 04 Multi-Head Attention, the KV Cache, and GQA

[Related practice and self-checks](../study/03-transformers.md#3-turn-a-full-pass-into-incremental-inference)

**RS · Live coding.** Based on an AGI Applied Scientist interview report dated September 26, 2026. This exercise uses single-layer causal self-attention. Requests in a batch have the same length, each input contains at least one valid token, and both K and V have per-head dimension `d`.

## The sequence and head axes

- **Sequence axis.** The current chunk has length `L` and the cache contains `P` tokens. Project only the new chunk and append its K and V to the cache along the sequence axis. Query `i` in the new chunk has absolute position `P+i` and can attend only to key positions `j ≤ P+i`. For `P=2, L=2`, the first query can attend to the first three keys and the second can attend to all four. Maintain a separate KV cache per layer and use the same positional encoding as in the full forward pass.
- **Head axis.** Split Q into `[B,Hq,L,d]`. The cached K and V each have shape `[B,Hkv,P+L,d]`. In MHA, `Hq=Hkv`. GQA requires `Hq % Hkv == 0`. For `Hq=4, Hkv=2`, the first two query heads use KV head 0 and the last two use KV head 1. Each query head applies softmax independently along the key axis.

## NumPy implementation

Reshape Q to `[B,Hkv,Hq/Hkv,L,d]` and broadcast K and V within each group. Compute `softmax(QKᵀ/√d + mask)V`, then merge the query heads and apply the output projection. The shapes of `wq`, `wk/wv`, and `wo` are `[C,Hq*d]`, `[C,Hkv*d]`, and `[Hq*d,C]`, respectively.

```python
import numpy as np


def split_heads(x, weight, heads, d):
    batch, length, _ = x.shape
    return (x @ weight).reshape(batch, length, heads, d).transpose(0, 2, 1, 3)


def cached_attention(x, wq, wk, wv, wo, hq, hkv, cache=None):
    if hq <= 0 or hkv <= 0 or hq % hkv:
        raise ValueError("expected a positive number of KV heads dividing the query heads")

    batch, length, _ = x.shape
    d = wq.shape[1] // hq
    q = split_heads(x, wq, hq, d).reshape(batch, hkv, hq // hkv, length, d)
    k = split_heads(x, wk, hkv, d)
    v = split_heads(x, wv, hkv, d)

    past = 0
    if cache is not None:
        old_k, old_v = cache
        past = old_k.shape[2]
        k = np.concatenate((old_k, k), axis=2)
        v = np.concatenate((old_v, v), axis=2)

    # scores has shape [B,Hkv,Hq/Hkv,L,P+L].
    scores = (q @ k[:, :, None].swapaxes(-1, -2)) / np.sqrt(d)
    query_pos = past + np.arange(length)
    key_pos = np.arange(past + length)
    visible = key_pos[None, :] <= query_pos[:, None]
    scores = np.where(visible, scores, -np.inf)
    weights = np.exp(scores - scores.max(axis=-1, keepdims=True))
    weights /= weights.sum(axis=-1, keepdims=True)

    context = (weights @ v[:, :, None]).reshape(batch, hq, length, d)
    merged = context.transpose(0, 2, 1, 3).reshape(batch, length, hq * d)
    return merged @ wo, (k, v)


rng = np.random.default_rng(7)
x = rng.normal(size=(2, 6, 8))
wq, wo = rng.normal(size=(8, 8)), rng.normal(size=(8, 8))
wk, wv = rng.normal(size=(8, 4)), rng.normal(size=(8, 4))
full, full_cache = cached_attention(x, wq, wk, wv, wo, 4, 2)
assert full_cache[0].shape == full_cache[1].shape == (2, 2, 6, 2)

for chunks in ((1,) * 6, (2, 1, 3)):
    start, cache, outputs = 0, None, []
    for size in chunks:
        block = x[:, start:start + size]
        result, cache = cached_attention(block, wq, wk, wv, wo, 4, 2, cache)
        outputs.append(result)
        start += size
    np.testing.assert_allclose(np.concatenate(outputs, axis=1), full, atol=1e-12)
    np.testing.assert_allclose(cache, full_cache, atol=1e-12)

# Check causality by changing the input from index 3 onward and comparing the first three positions.
changed = x.copy()
changed[:, 3:] += 10
changed_result, _ = cached_attention(changed, wq, wk, wv, wo, 4, 2)
np.testing.assert_allclose(changed_result[:, :3], full[:, :3], atol=1e-12)

# Repeat each KV projection head twice to get a per-head reference implementation.
wk_repeat = wk.reshape(8, 2, 2).repeat(2, axis=1).reshape(8, 8)
wv_repeat = wv.reshape(8, 2, 2).repeat(2, axis=1).reshape(8, 8)
mha, _ = cached_attention(x, wq, wk_repeat, wv_repeat, wo, 4, 4)
np.testing.assert_allclose(full, mha, atol=1e-12)

try:
    cached_attention(x, wq, wk, wv, wo, 3, 2)
except ValueError:
    pass
else:
    raise AssertionError("incompatible heads should be rejected")
```

**Follow-up on padding.** Keep a mask of valid key slots in the cache. For a batch of 2 with 5 slots, expand the `[2, 5]` key mask to `[2, 1, 1, 1, 5]`, then combine it with the mask based on actual positions. If valid lengths differ across the batch, use each sequence's own position indices. To return zeros for a fully masked row, use 0 in place of the row maximum of `-inf` when shifting logits and use 1 in place of the zero softmax denominator. In the example without padding, every query can always attend to itself.

**Cost.** Let `T=P+L`. The cache stores `2·B·Hkv·T·d` scalars per layer. The attention cost of single-token decoding is `O(B·Hq·T·d)`, while a full prefill costs `O(B·Hq·T²·d)`. Projections and cache copies add to both costs. The example's `concatenate` copies the existing cache on every call. A production service can preallocate a buffer or manage cache storage in blocks so it can reuse existing storage when writing new K and V.

Previous exercise → [03 · Maximum Money in K Consecutive Bags](03-max-money-k-consecutive-bags.md).
