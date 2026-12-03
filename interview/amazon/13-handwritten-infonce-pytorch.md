# Amazon 面试备考 · 13 手写 PyTorch InfoNCE

[同类练习与自测](../study/02-ml-foundations.md#3-从相似度排序到训练向量)

**RS / MLE · Medium · 电面、现场编码**。材料为 2026-02-10 的一则 Applied Scientist 实习面试记录。给同一设备上的两批非零浮点向量 `q, k ∈ ℝ^{B×D}`，下标相同的是正例，其余组内配对是负例。返回可反向传播的标量。

## 把配对写成两个分类问题

先把每个向量做 L2 归一化，点积就表示余弦相似度。设 `z[i,j] = cosine(q[i], k[j]) / τ`。以 `q[i]` 为锚点，正例的负对数概率是 `logsumexp(z[i,:]) − z[i,i]`。分母含一个正例和 `B−1` 个负例。以 key 为锚点时沿列做同样的计算，最后把两个方向的均值再平均。用交叉熵直接接收 logits，避免先指数化再取对数。 [PyTorch · Cross Entropy](https://docs.pytorch.org/docs/2.15/generated/torch.nn.functional.cross_entropy.html)

```python
from math import isfinite, log

import torch
import torch.nn.functional as F


def info_nce(q: torch.Tensor, k: torch.Tensor, tau: float = 0.07) -> torch.Tensor:
    if q.ndim != 2 or q.shape != k.shape or q.numel() == 0:
        raise ValueError("q and k must have the same nonempty [B, D] shape")
    if not isfinite(tau) or tau <= 0:
        raise ValueError("tau must be finite and positive")

    queries = F.normalize(q, dim=-1)
    keys = F.normalize(k, dim=-1)
    logits = (queries @ keys.T) / tau
    targets = torch.arange(q.shape[0], device=q.device)

    query_loss = F.cross_entropy(logits, targets)
    key_loss = F.cross_entropy(logits.T, targets)
    return (query_loss + key_loss) / 2


torch.manual_seed(5)
q = torch.randn(4, 8, dtype=torch.float64, requires_grad=True)
k = torch.randn_like(q, requires_grad=True)
loss = info_nce(q, k)
assert loss.ndim == 0 and torch.isfinite(loss)
loss.backward()
for tensor in (q, k):
    assert tensor.grad is not None and torch.isfinite(tensor.grad).all()

with torch.no_grad():
    rotation, _ = torch.linalg.qr(torch.randn(8, 8, dtype=q.dtype))
    torch.testing.assert_close(info_nce(q @ rotation, k @ rotation), loss)
    same = torch.ones_like(q)
    torch.testing.assert_close(info_nce(same, same), q.new_tensor(log(4)))
    torch.testing.assert_close(info_nce(q[:1], k[:1]), q.new_tensor(0.0))

    basis = torch.eye(3)
    together = info_nce(basis[[2, 0, 1]], basis[[2, 0, 1]], tau=0.5)
    aligned = info_nce(basis, basis, tau=0.5)
    keys_shifted = info_nce(basis, basis.roll(1, dims=0), tau=0.5)
    torch.testing.assert_close(together, aligned)
    torch.testing.assert_close(keys_shifted - aligned, basis.new_tensor(2.0))
```

矩阵乘法用 `O(B²D)` 时间和 `O(B²)` logits 空间。共同右乘正交矩阵保持内积和范数，因此 loss 不变。两批用同一顺序打乱时正例仍在对角线。只打乱其中一批，正例标签要随映射一起更新。若在多卡先收集全部 key，再按本地 query 计算交叉熵，正例下标要加上当前卡之前的 key 数。每个候选等分概率时 loss 等于 `log B`，可用全同向量构造，随机初始化的 logits 会有波动。只有一个配对时没有负例，loss 恒为 0。

## 三个常见追问

- **温度和梯度。** 一个方向里，若 `p[i,j] = softmax(z[i,:])[j]`，单行损失对原始相似度的梯度是 `(p[i,j] − 1[j=i]) / τ`。减小 `τ` 会让高分候选权重更集中，分错时梯度可能更大，已经很确信且正确时梯度会饱和。调温度时同时看检索指标和训练稳定性。
- **Hard negatives。** 相似度高的负例在 softmax 中权重更大，梯度贡献也更大。重复内容或同一实体可能是误标负例，可按实体去重、屏蔽这些非对角项或改用多正例目标。扩大 batch 会增加组内候选，收益还取决于负例质量和任务。题设的双向跨矩阵损失可对照 CLIP。SimCLR 把两组视图合并，每个锚点在排除自身后的 `2B−1` 个视图中选正例。 [CLIP · 图 3](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3) · [SimCLR · §2.1](https://proceedings.mlr.press/v119/chen20j/chen20j.pdf#page=2)
- **MoCo 队列。** 当前 query 对自身正 key 和队列里的历史负 key 做分类，候选数由队列容量控制。query 编码器通过反向传播更新，key 编码器用 `θ_k ← mθ_k + (1−m)θ_q` 更新，产出的 key 停止梯度后入队。这样不同批次的 key 编码变化较慢。本题的对称实现给 q、k 两侧都保留梯度。 [MoCo · §3.2](https://arxiv.org/html/1911.05722#S3.SS2)

上一题见 [12 · 递归 Schema 校验](12-recursive-schema-validation.md)。
