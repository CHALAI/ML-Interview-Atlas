# Apple 面试备考 · 03 查询图像相似度搜索

[同类练习与自测](../study/02-ml-foundations.md#3-从相似度排序到训练向量)

**MLE · Medium**。材料记为单次报告，日期为 2026-03-30。同一份材料把轮次分别写成现场编码和电面，备考按一道图像检索编码题处理。

给定预训练特征提取器 `extract_features(images)`，输入形状为 `[B, 3, H, W]`，输出 `[B, D]`。用同一套预处理和同一版本的模型编码语料与查询。语料向量分批提取、归一化后缓存，查询向量在线编码。单位向量的点积就是余弦相似度，对单位向量按欧氏距离从小到大排也等价，因为平方距离为 `2 − 2·dot`。[PyTorch normalize](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.normalize.html)

## Python 实现

练习假设提取器已经提供，如果它是 PyTorch 模型，调用方先设为 `eval()`。建索引与查询用相同设备。单张查询图也返回两维索引 `[Q, min(K, N)]`，这里的 `K` 先截断到非负。示例默认零向量的相似度为 0，并列由 `topk` 决定。需要稳定地按下标处理同分时，可在取前 K 个之前按分数稳定降序排列，从而覆盖卡在第 K 名的并列。需要以图搜图且排除查询图自身时，按图像 ID 屏蔽自身，再把 K 限制为可选图像的数量。[PyTorch topk](https://docs.pytorch.org/docs/stable/generated/torch.topk.html)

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


# 假提取器直接把一个像素的三个通道当作向量，无需下载模型。
images = torch.tensor([[1.0, 0.0, 0.0],
                       [0.0, 1.0, 0.0],
                       [1.0, 1.0, 0.0]]).reshape(3, 3, 1, 1)
index = ImageIndex(images, lambda batch: batch.flatten(1), batch_size=2)
assert index.search(images[0], top_k=2)[0].tolist() == [0, 2]
assert index.search(images[:2], top_k=1).tolist() == [[0], [1]]
assert index.search(images[0], top_k=8).shape == (1, 3)
assert index.search(images[:0], top_k=2).shape == (0, 2)
assert ImageIndex(images[:0], lambda batch: batch.flatten(1)).search(images[0]).shape == (1, 0)

# 提高第三张图的特征范数。原始点积会把它排第一，余弦排序保持原结果。
scaled = images * torch.tensor([1.0, 1.0, 100.0]).reshape(3, 1, 1, 1)
scaled_index = ImageIndex(scaled, lambda batch: batch.flatten(1))
assert scaled_index.search(images[0], top_k=2).tolist() == [[0, 2]]
```

**规模追问**　设有 `N` 张候选图、`Q` 个查询和 `D` 维向量。索引存储 `O(ND)`，精确点积耗时 `O(QND)`，另计模型推理和 Top-K 选择。一次生成的分数矩阵有 `Q×N` 个元素。矩阵放不下就分块扫描候选，每块保留 Top-K，再合并各块的候选，仍能得到精确结果。要进一步减少查询成本，可以用 ANN 取候选，再用原始向量精排，并相对于精确检索测 Recall@K、延迟和索引占用。

上一题见 [02 · 词袋相似度搜索](02-bag-of-words-search.md)。
