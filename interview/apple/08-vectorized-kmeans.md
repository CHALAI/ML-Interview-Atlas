# Apple 面试备考 · 08 向量化 K-Means

[同类练习与自测](../study/02-ml-foundations.md#2-从手算更新到训练循环)

**MLE · Medium**。材料标为低频（Low），最近一次记录为 2026-03-25，阶段为电话筛选或现场编程（`phone-screen` · `onsite-coding`）。

## 题目与约定

给定 `X`（`N × D`）和簇数 `k`，返回质心 `centroids`（`k × D`）和标签 `labels`（长度 `N`，编号 `0` 到 `k - 1`）。用 Lloyd 迭代最小化簇内平方距离之和。每轮把点分给最近质心，再按簇求均值。用固定种子从不同样本行初始化，重复样本仍可能产生相同质心。空簇保留旧质心，距离并列时取最小编号。最大质心位移不超过 `tol` 或用完 `max_iter` 时停止，返回前按更新后的质心再分配一次标签。

## NumPy 实现

平方 L2 距离展开为 `||x||² - 2 x·c + ||c||²`。点的平方范数为 `(N, 1)`，质心的平方范数为 `(k,)`，两者广播到矩阵乘积 `(N, k)`。直接用 `X[:, None, :] - centroids[None, :, :]` 也能求距离，会额外生成 `(N, k, D)` 的差值张量。更新时用 `bincount` 计数，`np.add.at` 按标签累加各行。`add.at` 会累加同一索引的每次出现，`sums[labels] += X` 遇到重复索引会漏加。Python 循环只控制迭代轮次。[NumPy bincount](https://numpy.org/doc/stable/reference/generated/numpy.bincount.html) · [NumPy ufunc.at](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.at.html)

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


# 重复点造成空簇。两个质心都保留在原位置。
centroids, labels = kmeans([[2], [2], [2]], k=2)
np.testing.assert_array_equal(centroids, [[2.0], [2.0]])
np.testing.assert_array_equal(labels, [0, 0, 0])

# 种子 0 选中 3 和 4。一次更新后，样本 3 改分到编号 1。
centroids, labels = kmeans([[0], [1], [3], [4]], k=2, max_iter=1, seed=0)
np.testing.assert_allclose(centroids, [[4 / 3], [4.0]])
np.testing.assert_array_equal(labels, [0, 0, 1, 1])

# 坐标有很大的共同偏移时，先平移到局部坐标再聚类。
large = 1e12 + np.array([[0.0], [1.0], [10.0], [11.0]])
centroids, labels = kmeans(large - large[0], k=2)
np.testing.assert_allclose(centroids[:, 0], [0.5, 10.5])
np.testing.assert_array_equal(labels, [0, 0, 1, 1])
```

## 复杂度与追问

- 每轮分配耗时 `O(N k D)`，计数和更新耗时 `O(ND + kD)`。运行 `T` 轮后还要分配一次标签，总耗时 `O((T + 1) N k D)`。迭代额外空间为 `O(N k + kD + N)`，主要是距离矩阵。输入若需转换为 `float64`，转换副本另占 `O(ND)`。大 `N` 时可按 `B` 行分块做最近质心搜索，距离矩阵缩至 `O(B k)`。
- 展开式在坐标很大而点和质心很接近时会损失有效精度，也可能溢出。`float64` 和把舍入产生的负值截到 0 只能缓解部分误差。可先对所有坐标做共同平移或统一缩放，或者按块用坐标差直接求平方距离。
- 在 PyTorch 中，`X.unsqueeze(1)` 和 `centroids.unsqueeze(0)` 分别得到 `(N, 1, D)` 和 `(1, k, D)`。展开式可用 `sum(dim=1, keepdim=True)` 让点平方范数保留列轴，累加可用 `index_add_`。
- Lloyd 迭代的目标值在精确运算下不增，最终结果受初始化影响。可以用 k-means++ 按到现有质心的最近平方距离加权抽取下一质心，或多次重启并选簇内平方距离之和最低的一次。
- 聚类质量可以先算 `Σᵢ ||Xᵢ − centroids[labels[i]]||²`。给不同随机种子比较结果时，直接比这个目标，簇编号可以互换。若一次迭代预算用尽，返回的标签与最后的质心对齐，各质心可能还要再更新才能等于该标签分组的均值。

上一题见 [07 · Transformer 多头注意力与掩码](07-transformer-attention-masks.md)。
