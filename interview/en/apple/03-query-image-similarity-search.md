# Apple Interview Prep · 03 Query Image Similarity Search

[Related practice and self-checks](../study/02-ml-foundations.md#3-from-similarity-ranking-to-learning-embeddings)

**MLE · Medium**. The source lists this as a single report dated 2026-03-30. It describes the round as both onsite coding and a phone screen, so treat it as an image retrieval coding exercise for preparation.

Given a pretrained feature extractor `extract_features(images)` with input shape `[B, 3, H, W]` and output shape `[B, D]`, use the same preprocessing and model version to encode the corpus and the queries. Extract corpus vectors in batches, normalize them, and cache them. Encode query vectors online. The dot product of unit vectors equals their cosine similarity. Ranking unit vectors by ascending Euclidean distance yields the same ordering because the squared distance is `2 − 2·dot`. [PyTorch normalize](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.normalize.html)

## Python Implementation

The exercise supplies the extractor. If it is a PyTorch model, the caller first switches it to `eval()` mode. Use the same device to build and query the index. Even a single query image returns a two-dimensional index tensor of shape `[Q, min(K, N)]`, with `K` clamped to zero or above. In this example, a zero vector yields a similarity of 0, and `topk` determines the order of tied results. For consistent tie-breaking by index, perform a stable descending sort by score before taking the first K results. This also handles ties that cross the Kth position. To exclude a query image from its own results, mask it by image ID and cap K at the number of eligible images. [PyTorch topk](https://docs.pytorch.org/docs/stable/generated/torch.topk.html)

```python
import torch
import torch.nn.functional as F


class ImageIndex:
    @torch.inference_mode()
    def __init__(self, corpus, extract_features, batch_size=128):
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")
        self.extract_features = extract_features
        self.size = len(corpus)
        parts = [
            self._embed(corpus[start:start + batch_size])
            for start in range(0, self.size, batch_size)
        ]
        self.vectors = torch.cat(parts, dim=0) if parts else None

    def _embed(self, images):
        return F.normalize(self.extract_features(images).float(), dim=-1)

    @torch.inference_mode()
    def search(self, queries, top_k=1):
        if queries.ndim == 3:
            queries = queries.unsqueeze(0)
        k = min(max(top_k, 0), self.size)
        if k == 0 or len(queries) == 0:
            return torch.empty((len(queries), k), dtype=torch.long, device=queries.device)

        query_vectors = self._embed(queries)
        scores = query_vectors @ self.vectors.T
        return scores.topk(k, dim=-1).indices


# The mock extractor uses the three channels of one pixel as the vector, so it needs no model download.
images = torch.tensor([[1.0, 0.0, 0.0],
                       [0.0, 1.0, 0.0],
                       [1.0, 1.0, 0.0]]).reshape(3, 3, 1, 1)
index = ImageIndex(images, lambda batch: batch.flatten(1), batch_size=2)
assert index.search(images[0], top_k=2)[0].tolist() == [0, 2]
assert index.search(images[:2], top_k=1).tolist() == [[0], [1]]
assert index.search(images[0], top_k=8).shape == (1, 3)
assert index.search(images[:0], top_k=2).shape == (0, 2)
assert ImageIndex(images[:0], lambda batch: batch.flatten(1)).search(images[0]).shape == (1, 0)

# Increase the norm of the third image’s features. The raw dot product would rank it first. Cosine preserves the original order.
scaled = images * torch.tensor([1.0, 1.0, 100.0]).reshape(3, 1, 1, 1)
scaled_index = ImageIndex(scaled, lambda batch: batch.flatten(1))
assert scaled_index.search(images[0], top_k=2).tolist() == [[0, 2]]
```

**Scaling follow-up.** Let `N` be the number of candidate images, `Q` the number of queries, and `D` the vector dimension. The index uses `O(ND)` storage. Exact dot products take `O(QND)` time, with additional costs for model inference and top-K selection. Computing all scores at once produces `Q×N` elements. If the matrix does not fit in memory, scan candidates in blocks, keep the top K from each block, and merge those candidates to get the same exact result. To reduce query cost further, retrieve candidates with approximate nearest-neighbor search (ANN), rerank them with the original vectors, and measure Recall@K, latency, and index footprint against exact search.

See the previous problem, [02 · Bag-of-Words Similarity Search](02-bag-of-words-search.md).
