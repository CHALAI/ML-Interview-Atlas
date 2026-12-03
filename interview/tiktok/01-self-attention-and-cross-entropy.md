# TikTok 面试备考 · 01 手写注意力与二元交叉熵

[同类练习与自测](../study/03-transformers.md#1-先写数值运算)

**MLE / RS · Hard**。材料将频次标为 Medium，最近记录为 2026-10-15，覆盖电面和现场编码。练习时先写缩放点积与 BCE，再把同一段注意力复用到多头和 decoder block。

**题面。** 输入浮点张量 `Q[B,Tq,d_k]`、`K[B,Tk,d_k]`、`V[B,Tk,d_v]` 和可选的布尔掩码，输出 `[B,Tq,d_v]` 的加权值。多头版在 batch 和序列间多一个头轴。另给一组 `[B]` 的二分类 logits 和标签，求平均 BCE。

## 白板先讲清两个公式

- **注意力。** 用 `Q @ Kᵀ / sqrt(d_k)` 得到每个 query 对所有 key 的分数，沿 key 轴做 softmax，再对 V 加权。若 Q、K 的分量近似独立、均值为 0、方差为 1，点积方差约为 `d_k`。除以 `sqrt(d_k)` 后分数尺度更稳定，softmax 较少在初始化时就饱和。多头拆分后 Q/K/V 是 `[B,H,T,d_k]`，分数是 `[B,H,T,T]`。[Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- **BCE。** 令 `p = sigmoid(z)`。标签 `y ∈ {0,1}` 的 Bernoulli 似然是 `p^y (1-p)^(1-y)`。取负对数得到 `−y log(p) − (1−y) log(1−p)`，最后对 batch 取均值。直接算概率再取对数会在极端 logits 上碰到 0 或 1。化为 `softplus(z) − y·z` 后，可以写成 `max(z,0) − y·z + log1p(exp(−abs(z)))`。预测很确信又判错时损失约为 `abs(z)`，判对则趋近零。[PyTorch BCEWithLogitsLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html)

## NumPy 实现

示例使用非空、有限的输入。`mask=True` 表示允许读该 key。因果掩码 `[T,T]` 可直接广播到所有头，batch 内按 key 标记的 mask 要扩为 `[B,1,1,T]`。全遮挡行的权重约定为零。下面写的是 decoder-only、Post-LN 的最小实现，省略 dropout、线性层偏置和 LayerNorm 的可训练仿射参数。

```python
import numpy as np


def self_attention(q, k, v, mask=None):
    # q、k 的尾维相同，k、v 的序列长度相同。
    scores = (q @ np.swapaxes(k, -1, -2)) / np.sqrt(q.shape[-1])
    if mask is not None:
        scores = np.where(mask, scores, -np.inf)

    row_max = scores.max(axis=-1, keepdims=True)
    shifted = scores - np.where(np.isfinite(row_max), row_max, 0.0)
    weights = np.exp(shifted)
    # 正常行至少有一个 exp(0)=1，全遮挡行保持全零。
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

    # qkv_weight: [C,3C]，out_weight: [C,C]。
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
    # FFN 逐位置复用参数，把 C 维先升到 C_ff 再降回 C。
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

**FFN 追问。** 注意力负责在 token 之间传递信息。FFN 对每个 token 独立做共享参数的非线性特征变换。注意力分数和权重占 `O(BHT²)` 空间，等长自注意力的核心计算为 `O(BHT²d_k)`，投影与 FFN 另计。练习时给 MHA 25 分钟，给完整 decoder block 30 分钟。先定张量轴和 mask 的布尔含义，最后改一个未来 token 检查因果性。
