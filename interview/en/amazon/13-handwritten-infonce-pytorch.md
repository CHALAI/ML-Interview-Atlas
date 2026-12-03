# Amazon Interview Prep · 13 Implementing InfoNCE in PyTorch from Scratch

[Related practice and self-checks](../study/02-ml-foundations.md#3-from-similarity-ranking-to-learning-embeddings)

**RS / MLE · Medium · Phone screen, live coding.** Based on an Applied Scientist internship interview report dated 2026-02-10. Given two batches of nonzero floating-point vectors `q, k ∈ ℝ^{B×D}` on the same device, treat pairs with matching indices as positives and all other pairs within the batch as negatives. Return a scalar that supports backpropagation.

## Formulate the Pairings as Two Classification Problems

L2-normalize each vector so their dot product is cosine similarity. Let `z[i,j] = cosine(q[i], k[j]) / τ`. With `q[i]` as the anchor, the negative log probability of its positive is `logsumexp(z[i,:]) − z[i,i]`. The denominator includes one positive and `B−1` negatives. With a key as the anchor, perform the same calculation down the columns, then average the mean losses for the two directions. Pass the logits directly to cross-entropy to avoid explicitly exponentiating and then taking a logarithm. [PyTorch · Cross Entropy](https://docs.pytorch.org/docs/2.15/generated/torch.nn.functional.cross_entropy.html)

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

Matrix multiplication takes `O(B²D)` time and the logits use `O(B²)` space. Right-multiplying both batches by the same orthogonal matrix preserves dot products and norms, leaving the loss unchanged. Applying the same permutation to both batches keeps the positives on the diagonal. If you shuffle only one batch, update the labels to follow the positive pairs. If you gather keys across multiple GPUs and compute cross-entropy for local queries, offset the positive indices by the number of keys on preceding GPUs. When all candidates have equal probability, the loss is `log B`. Use identical vectors to construct this case. Logits from random initialization vary. With only one pair, there are no negatives and the loss is always zero.

## Three Common Follow-ups

- **Temperature and gradients.** In one direction, write `p[i,j] = softmax(z[i,:])[j]`. The gradient of a single row's loss with respect to the raw similarity is `(p[i,j] − 1[j=i]) / τ`. Lowering `τ` concentrates more weight on high-scoring candidates. Gradients can grow for mistakes and saturate once a prediction is already correct and highly confident. Monitor retrieval metrics and training stability while tuning the temperature.
- **Hard negatives.** High-similarity negatives receive more softmax weight and therefore contribute more to the gradient. Duplicates or other examples of the same entity can be false negatives. Deduplicate by entity, mask the affected off-diagonal entries, or use a multi-positive objective. A larger batch provides more in-batch candidates, with gains depending on the quality of negatives and the task. CLIP is a reference for the exercise's bidirectional loss across the two batches. SimCLR combines both batches of views, so each anchor picks its positive from the `2B−1` views that remain after excluding itself. [CLIP · Figure 3](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3) · [SimCLR · Section 2.1](https://proceedings.mlr.press/v119/chen20j/chen20j.pdf#page=2)
- **MoCo queue.** Each current query classifies its own positive key against historical negative keys in the queue. The queue's capacity controls the number of candidates. Backpropagation updates the query encoder. The key encoder is updated by `θ_k ← mθ_k + (1−m)θ_q`, and its keys are detached before they are enqueued. This slows changes in how keys are encoded across batches. The symmetric implementation in this exercise keeps gradients on both the query and key sides. [MoCo · Section 3.2](https://arxiv.org/html/1911.05722#S3.SS2)

See the previous question, [12 · Recursive Schema Validation](12-recursive-schema-validation.md).
