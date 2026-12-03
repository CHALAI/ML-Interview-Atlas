# Apple 面试备考 · 02 词袋相似度搜索

[同类练习与自测](../study/02-ml-foundations.md#3-从相似度排序到训练向量)

**MLE · Medium · phone screen**。材料标为单次报告，日期为 2026-05-05。

## 题目与约定

只用 Python 标准库，从语料构建词袋（BoW），按查询与每篇文档的余弦相似度降序返回前 `top_k` 个 `(文档下标, 分数)`。下标从 0 开始，同分时下标小的排在前面。

文本先转小写，用 `[a-z0-9]+` 提取连续的英文字母和数字。词表只从语料构建，按字典序分配列号。向量记录各词的出现次数，词表外的词（OOV）跳过。余弦相似度等于点积除以两个向量的 L2 范数之积，因而整体放大词频不会改变分数。遇到任意零向量时，搜索约定分数为 `0.0`，包括空文本和查询词全部在词表外的情况。`top_k <= 0` 或语料为空时返回空列表。

先手算一组区分词频与余弦的例子。以 `coffee` 为查询，`"coffee tea tea"` 和 `"coffee"` 都出现一次 coffee，余弦却分别是 `1/√5` 和 `1`。额外的 tea 会增加前一篇文档的范数。

## Python 实现

```python
import re
from math import isclose, sqrt
from typing import Dict, List


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def build_vocab(corpus: List[str]) -> Dict[str, int]:
    terms = {token for document in corpus for token in tokenize(document)}
    return {term: column for column, term in enumerate(sorted(terms))}


def vectorize(text: str, vocab: Dict[str, int]) -> List[float]:
    counts = [0.0] * len(vocab)
    for term in tokenize(text):
        if term in vocab:
            counts[vocab[term]] += 1.0
    return counts


def cosine_similarity(a: List[float], b: List[float]) -> float:
    if len(a) != len(b):
        raise ValueError("vectors must have the same length")

    length_a = sqrt(sum(value * value for value in a))
    length_b = sqrt(sum(value * value for value in b))
    if length_a == 0.0 or length_b == 0.0:
        return 0.0

    dot_product = sum(left * right for left, right in zip(a, b))
    return dot_product / (length_a * length_b)


def similarity_search(query: str, corpus: List[str], top_k: int = 5) -> List[tuple]:
    if top_k <= 0:
        return []

    vocab = build_vocab(corpus)
    query_counts = vectorize(query, vocab)
    ranked = []
    for index, document in enumerate(corpus):
        score = cosine_similarity(query_counts, vectorize(document, vocab))
        ranked.append((index, score))

    ranked.sort(key=lambda match: (-match[1], match[0]))
    return ranked[:top_k]


vocab = build_vocab(["Tea, coffee tea", "COFFEE 42"])
corpus = ["Milk tea, TEA!", "Coffee tea", "Coffee only", ""]

assert tokenize("Tea, 42! TEA?") == ["tea", "42", "tea"]
assert vocab == {"42": 0, "coffee": 1, "tea": 2}
assert vectorize("Tea, tea; unknown", vocab) == [0.0, 0.0, 2.0]
assert isclose(cosine_similarity([2.0, 2.0], [1.0, 1.0]), 1.0)
assert [index for index, _ in similarity_search("Tea + Coffee 99", corpus, 3)] == [1, 0, 2]
assert similarity_search("unknown", corpus, 6) == [
    (0, 0.0), (1, 0.0), (2, 0.0), (3, 0.0)
]
coffee_matches = similarity_search("coffee", ["coffee tea tea", "coffee"])
assert [index for index, _ in coffee_matches] == [1, 0]
assert isclose(coffee_matches[1][1], 1 / sqrt(5))
assert similarity_search("coffee", ["coffee", "coffee coffee"], 1) == [(0, 1.0)]
assert similarity_search("coffee", []) == []
```

## 复杂度

设 `D` 为文档数，`V` 为词表大小，`C` 和 `Q` 分别为语料与查询的字符总数。

- 建词表要遍历全部文档，扫描时间为 `O(C + D)`，词表排序需要 `O(V log V)` 次词项比较。
- 文档向量化需要再次扫描语料，并为每篇文档初始化长度为 `V` 的零向量，时间为 `O(C + D + DV)`。查询向量化需要 `O(Q + V)`。
- 稠密余弦打分需要 `O(DV)`，分数排序的最坏时间为 `O(D log D)`。
- 逐篇向量化只保留当前文档向量，词表、向量和排序结果合计占用 `O(V + D)` 个存储单元。分词列表也会暂存当前文本的所有词，额外空间取决于最长的单篇文本或查询。

## 面试追问

- **词袋的局限**。词袋只保留词频，调换词序会得到相同向量。`dog` 和 `dogs` 在本题中占不同的列。需要匹配短语时，可以加入相邻词对。
- **稀疏向量**。用词到计数的字典保存非零项。预存文档的 L2 范数后，点积遍历较短的字典，查找共享词的权重。
- **倒排索引**。给每个词保存包含它的文档及权重，查询时沿查询词的倒排表累加点积。若正分文档不足 `top_k`，按下标补入零分文档以保留原排序规则。
- **连续查询**。把词表、稀疏文档向量和范数变成同一份索引，查询只构建自己的向量。若要加入新文档并重算 TF-IDF，词项的文档频次和索引权重应一起换版本。
- **TF-IDF**。把词频乘以 `log((D+1)/(df+1))+1`，其中 `df` 是包含该词的文档数。这样常见词在向量中的相对权重会下降，打分仍可用余弦。

上一题见 [01 · Kubernetes 服务过滤与依赖链](01-kubernetes-service-dependencies.md)。
