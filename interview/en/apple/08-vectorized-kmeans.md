# Apple Interview Prep · 08 Vectorized K-Means

[Related practice and self-checks](../study/02-ml-foundations.md#2-from-a-hand-calculation-to-a-training-loop)

**MLE · Medium**. The source marks this as low frequency, last reported on 2026-03-25 in a phone screen or onsite coding interview (`phone-screen` · `onsite-coding`).

## Problem and conventions

Given `X` (`N × D`) and the number of clusters `k`, return the centroids `centroids` (`k × D`) and labels `labels` (length `N`, numbered from `0` to `k - 1`). Use Lloyd's algorithm to minimize the sum of squared distances within clusters. Each iteration assigns points to their nearest centroid and then computes the mean of each cluster. Use a fixed seed to initialize centroids from distinct sample rows. Duplicate samples can still produce identical centroids. An empty cluster keeps its old centroid, and a tie in distance goes to the lowest cluster index. Stop when the largest centroid displacement is at most `tol` or when `max_iter` iterations have been used. Reassign labels once using the updated centroids before returning.

## NumPy implementation

Expand the squared L2 distance as `||x||² - 2 x·c + ||c||²`. The point squared norms have shape `(N, 1)`, and the centroid squared norms have shape `(k,)`. Both broadcast to the shape of the matrix product `(N, k)`. Computing differences directly with `X[:, None, :] - centroids[None, :, :]` also works and creates an additional `(N, k, D)` tensor. To update the centroids, use `bincount` to count points and `np.add.at` to sum rows by label. `add.at` accumulates every occurrence of a repeated index. `sums[labels] += X` can skip contributions when indices repeat. The Python loop only controls the iteration count. [NumPy bincount](https://numpy.org/doc/stable/reference/generated/numpy.bincount.html) · [NumPy ufunc.at](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.at.html)

```python
from operator import index

import numpy as np


def kmeans(X, k, max_iter=100, tol=1e-4, seed=0):
    X = np.asarray(X)
    if X.ndim != 2 or X.size == 0 or np.iscomplexobj(X):
        raise ValueError("X must be a nonempty real (N, D) matrix")
    X = X.astype(np.float64, copy=False)
    if not np.isfinite(X).all():
        raise ValueError("X must contain only finite values")

    n = X.shape[0]
    k, max_iter, tol = index(k), index(max_iter), float(tol)
    if not 1 <= k <= n:
        raise ValueError("k must be between 1 and N")
    if max_iter < 1 or not np.isfinite(tol) or tol < 0:
        raise ValueError("max_iter must be positive and tol finite and nonnegative")

    rng = np.random.default_rng(seed)
    centroids = X[rng.choice(n, size=k, replace=False)]
    x_sq = np.einsum("ij,ij->i", X, X)[:, None]

    def assign(centers):
        distances = X @ centers.T
        distances *= -2.0
        distances += x_sq
        distances += np.einsum("ij,ij->i", centers, centers)
        np.maximum(distances, 0.0, out=distances)
        return distances.argmin(axis=1)

    for _ in range(max_iter):
        labels = assign(centroids)
        counts = np.bincount(labels, minlength=k)[:, None]
        sums = np.zeros_like(centroids)
        np.add.at(sums, labels, X)
        updated = centroids.copy()
        np.divide(sums, counts, out=updated, where=counts > 0)
        shift = np.linalg.norm(updated - centroids, axis=1).max()
        centroids = updated
        if shift <= tol:
            break

    return centroids, assign(centroids)


# Duplicate points create an empty cluster. Both centroids stay where they started.
centroids, labels = kmeans([[2], [2], [2]], k=2)
np.testing.assert_array_equal(centroids, [[2.0], [2.0]])
np.testing.assert_array_equal(labels, [0, 0, 0])

# Seed 0 selects 3 and 4. After one update, the point at 3 moves to cluster 1.
centroids, labels = kmeans([[0], [1], [3], [4]], k=2, max_iter=1, seed=0)
np.testing.assert_allclose(centroids, [[4 / 3], [4.0]])
np.testing.assert_array_equal(labels, [0, 0, 1, 1])

# With a large shared offset, shift to local coordinates before clustering.
large = 1e12 + np.array([[0.0], [1.0], [10.0], [11.0]])
centroids, labels = kmeans(large - large[0], k=2)
np.testing.assert_allclose(centroids[:, 0], [0.5, 10.5])
np.testing.assert_array_equal(labels, [0, 0, 1, 1])
```

## Complexity and follow-up questions

- Each assignment takes `O(N k D)` time. Counting and updating take `O(ND + kD)`. The final label assignment after `T` iterations brings total time to `O((T + 1) N k D)`. The iterations use `O(N k + kD + N)` additional space, mostly for the distance matrix. If the input needs a conversion to `float64`, the converted copy takes another `O(ND)`. When `N` is large, search for the nearest centroid in blocks of `B` rows to shrink the distance matrix to `O(B k)`.
- The expanded formula can lose significant digits when the coordinates are large and points are close to their centroids. It can also overflow. Using `float64` and clipping negative rounding artifacts to zero only address part of the error. Apply a common translation or uniform scaling to all coordinates, or calculate squared distances directly from coordinate differences in blocks.
- In PyTorch, `X.unsqueeze(1)` and `centroids.unsqueeze(0)` produce shapes `(N, 1, D)` and `(1, k, D)`, respectively. For the expanded formula, `sum(dim=1, keepdim=True)` retains the column axis for the point squared norms. Use `index_add_` to accumulate points by cluster.
- In exact arithmetic, the objective of Lloyd's algorithm never increases. The final result depends on initialization. Use k-means++ to sample the next centroid with weights given by squared distances to the nearest existing centroid. Another option is to restart several times and keep the run with the smallest sum of squared distances within clusters.
- To assess clustering quality, compute `Σᵢ ||Xᵢ − centroids[labels[i]]||²`. Compare this objective directly across random seeds since cluster IDs are interchangeable. If the iteration budget runs out, the returned labels are aligned with the final centroids. The centroids may still need another update to equal the means of the groups defined by those labels.

See the previous problem, [07 · Transformer Multi-Head Attention and Masks](07-transformer-attention-masks.md).
