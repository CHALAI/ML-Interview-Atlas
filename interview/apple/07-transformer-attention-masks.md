# Apple 面试备考 · 07 Transformer 多头注意力与掩码

**MLE · Medium**。材料记录频次为 Low，最近一次为 2026-06-16，出现在电面和 onsite coding。

## 白板先写维度

输入 `x` 和输出都是 `[B, T, C]`。设有 `H` 个头、每头维度 `d = C/H`。从同一个输入投影出 Q、K、V，各自变成 `[B, H, T, d]`。用 `Q @ K.transpose(-2, -1) / sqrt(d)` 求 `[B, H, T, T]` 分数。每行对应一个 query，沿最后一维的 key 位置做 softmax，再乘 V。拼回 `[B, T, C]`，最后做输出投影。

下面的布尔值 `True` 代表遮挡。padding mask 是 `[B,T]`，扩成 `[B,1,1,T]`，挡住对应的 key。causal mask 是上三角的 `[T,T]`，通过广播阻止 query 看后面的 token。两种掩码用逻辑或合并。换用库函数时重新核对约定，PyTorch 的 `MultiheadAttention.key_padding_mask` 用 True 表示忽略，`scaled_dot_product_attention` 的布尔 `attn_mask` 用 True 表示参与。[PyTorch MultiheadAttention](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html) · [PyTorch SDPA](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html)

## PyTorch 实现

普通行在 softmax 之前用 `−inf` 遮住分数。一整行都被遮挡时，softmax 没有可归一化的权重。暂时将该行分数置零，归一化后把所有遮挡项设为零。这里的输出投影无偏置，所以没有可见 key 的位置最终输出也是零。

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
```

**复杂度。** 注意力核心是 `O(BHT²d)` 时间和 `O(BHT²)` 分数／权重空间，线性投影另计 `O(BTC²)` 时间。padding mask 约束的是读哪些 key。若下游还要求 padding **query** 的输出为 0，需要另外按 query 位置清零。

上一题见 [06 · 从零实现图像滤波](06-image-filter-from-scratch.md)。
