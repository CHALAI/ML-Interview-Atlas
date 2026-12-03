# Apple Interview Prep · 07 Transformer Multi-Head Attention and Masks

[Related practice and self-checks](../study/03-transformers.md#2-add-heads-and-masks-to-the-same-attention-function)

**MLE · Medium**. The source records this as low frequency, last reported on 2026-06-16 in phone screens and onsite coding interviews.

## Start with tensor shapes on the whiteboard

The input `x` and the output both have shape `[B, T, C]`. Let `H` be the number of heads and `d = C/H` the dimension per head. Project the same input to Q, K, and V, each with shape `[B, H, T, d]`. Compute scores of shape `[B, H, T, T]` using `Q @ K.transpose(-2, -1) / sqrt(d)`. Each row corresponds to a query. Apply softmax over the key positions on the last axis, then multiply by V. Concatenate the heads back to `[B, T, C]` and apply the output projection.

In the implementation below, a Boolean `True` means blocked. The padding mask has shape `[B, T]` and lives on the same device as the input. Expanding it to `[B, 1, 1, T]` masks the corresponding keys. The causal mask is an upper-triangular `[T, T]` tensor that broadcasts to prevent queries from attending to later tokens. Combine the masks with a logical OR. For example, if the first of three tokens is left padding, the sets of visible keys by row are the empty set, `{1}`, and `{1, 2}` with zero-based indices. Check the convention again when switching library functions. In PyTorch, `MultiheadAttention.key_padding_mask` uses `True` to ignore a key, and the Boolean `attn_mask` in `scaled_dot_product_attention` uses `True` to include it. [PyTorch MultiheadAttention](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html) · [PyTorch SDPA](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html)

## PyTorch implementation

For rows with visible keys, set blocked scores to `−inf` before softmax. If an entire row is blocked, softmax has no weights it can normalize. Temporarily set that row's scores to zero, then zero out all blocked entries after normalization. The output projection has no bias, so positions with no visible keys also produce zero output.

```python
import torch
from torch import nn


class SelfAttention(nn.Module):
    def __init__(self, hidden, heads):
        super().__init__()
        if hidden <= 0 or heads <= 0 or hidden % heads:
            raise ValueError("hidden size must be a positive multiple of heads")
        self.heads = heads
        self.head_dim = hidden // heads
        self.qkv = nn.Linear(hidden, 3 * hidden)
        self.out = nn.Linear(hidden, hidden, bias=False)

    def forward(self, x, key_padding=None, *, causal=False):
        batch, tokens, hidden = x.shape
        projected = self.qkv(x).reshape(batch, tokens, 3, self.heads, self.head_dim)
        query, key, value = projected.permute(2, 0, 3, 1, 4).unbind(0)

        scores = (query @ key.transpose(-2, -1)) * (self.head_dim ** -0.5)
        blocked = torch.zeros(1, dtype=torch.bool, device=x.device)
        if key_padding is not None:
            if key_padding.shape != (batch, tokens) or key_padding.dtype != torch.bool:
                raise ValueError("key_padding must be a boolean tensor of shape [B, T]")
            if key_padding.device != x.device:
                raise ValueError("key_padding must be on the same device as x")
            blocked = key_padding[:, None, None, :]
        if causal:
            future = torch.ones((tokens, tokens), dtype=torch.bool, device=x.device).triu(1)
            blocked = blocked | future

        scores = scores.masked_fill(blocked, float("-inf"))
        scores = torch.where(blocked.all(dim=-1, keepdim=True), 0.0, scores)
        attention = scores.softmax(dim=-1).masked_fill(blocked, 0.0)
        combined = (attention @ value).transpose(1, 2).reshape(batch, tokens, hidden)
        return self.out(combined)


torch.manual_seed(0)
module = SelfAttention(8, 2)
x = torch.randn(2, 4, 8)
changed = x.clone()
changed[:, -1] += 10.0

assert module(x).shape == (2, 4, 8)
torch.testing.assert_close(module(x, causal=True)[:, :-1], module(changed, causal=True)[:, :-1])

padding = torch.tensor([[False, False, False, True], [True, True, True, True]])
y = module(x, key_padding=padding)
torch.testing.assert_close(y[0, :-1], module(changed, key_padding=padding)[0, :-1])
assert torch.isfinite(y).all()
assert torch.count_nonzero(y[1]) == 0

left_padding = torch.tensor([[True, False, False, False], [False] * 4])
y = module(x, key_padding=left_padding, causal=True)
assert y[0, 0].count_nonzero() == 0  # The first row has no visible key. Later positions still have valid keys.
changed_padding = x.clone()
changed_padding[0, 0] += 100.0
torch.testing.assert_close(y, module(changed_padding, key_padding=left_padding, causal=True))
y.square().sum().backward()
assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in module.parameters())
```

**Complexity.** The core attention computation takes `O(BHT²d)` time and `O(BHT²)` space for scores and weights. The linear projections add `O(BTC²)` time. The padding mask controls which keys a query can read. If downstream code also expects zero output for padding **queries**, explicitly zero those query positions.

See the previous problem, [06 · Image Filtering from Scratch](06-image-filter-from-scratch.md).
