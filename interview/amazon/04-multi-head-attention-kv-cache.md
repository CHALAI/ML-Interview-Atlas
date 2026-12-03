# Amazon 面试备考 · 04 多头注意力、KV Cache 与 GQA

[同类练习与自测](../study/03-transformers.md#3-把整段前向改成增量推理)

**RS · 现场编码**。材料记录为 2026-09-26 的一次 AGI Applied Scientist 面试。练习采用单层因果自注意力，同一批请求长度相同，每次输入至少一个有效 token，K 和 V 的每头宽度均为 `d`。

## 两个容易写错的轴

- **时间轴。** 当前块长为 `L`，已有 `P` 个缓存 token。只投影新块，沿序列轴将新 K/V 接到历史缓存尾部。新块第 `i` 个 query 的绝对位置为 `P+i`，只允许读取 key 位置 `j ≤ P+i`。例如 `P=2, L=2` 时，两行分别可以读前三个和全部四个 key。每层各存一份 KV，保持位置编码与全量前向一致。
- **头轴。** Q 拆成 `[B,Hq,L,d]`，缓存中的 K/V 各是 `[B,Hkv,P+L,d]`。MHA 取 `Hq=Hkv`，GQA 要求 `Hq % Hkv == 0`。若 `Hq=4, Hkv=2`，前两个 query 头读 KV 头 0，后两个读头 1。每个 query 头独立沿 key 轴做 softmax。

## NumPy 实现

把 Q 拆成 `[B,Hkv,Hq/Hkv,L,d]`，让 K/V 在组内广播。计算 `softmax(QKᵀ/√d + mask)V` 后，合并 query 头并做输出投影。权重 `wq`、`wk/wv`、`wo` 的形状分别为 `[C,Hq*d]`、`[C,Hkv*d]`、`[Hq*d,C]`。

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

    # scores 形状为 [B,Hkv,Hq/Hkv,L,P+L]。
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

# 因果自测。修改下标 3 起的输入后，前三个位置保持一致。
changed = x.copy()
changed[:, 3:] += 10
changed_result, _ = cached_attention(changed, wq, wk, wv, wo, 4, 2)
np.testing.assert_allclose(changed_result[:, :3], full[:, :3], atol=1e-12)

# 将每个 KV 投影头复制两份，得到逐头写法的参照。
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

**Padding 追问。** 为缓存里的 key 保留有效位掩码。例如批次为 2、缓存中共 5 个槽位时，`[2, 5]` 的 key 掩码要扩成 `[2, 1, 1, 1, 5]`，再同实际位置掩码组合。批内有效长度不等时，用各样本自己的位置编号。全遮挡行可约定输出零，减去行最大值时用 0 代替该行的 `-inf`，并用 1 代替 softmax 的零分母。示例的无 padding 版本每行总能看到自身。

**成本。** 设 `T=P+L`。缓存每层存 `2·B·Hkv·T·d` 个标量。单 token 解码的注意力计算为 `O(B·Hq·T·d)`，完整 prefill 为 `O(B·Hq·T²·d)`，两者都另计投影和缓存复制。示例中的 `concatenate` 每次会复制历史缓存。实际服务可预分配缓冲区或按块管理，写入新 K/V 时复用已有缓存。

上一题见 [03 · 连续 K 个钱袋的最大金额](03-max-money-k-consecutive-bags.md)。
