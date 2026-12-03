# Apple 面试备考 · 05 在线文本分类与词向量更新

[同类练习与自测](../study/02-ml-foundations.md#3-从相似度排序到训练向量)

**MLE · Medium · phone screen**。材料标为单次报告，日期为 2025-12-11。

练习用逐条到达的带标签文本，标签是预先约定范围内的整数 ID，每条训练记录只读一次。`predict(text)` 返回类别，`observe(text, label)` 返回**更新前的交叉熵**，并立即做一步 SGD。词不需要预先收集，首次出现时也会被确定性地哈希到固定词桶。桶冲突会共享同一行参数，桶数是内存与冲突之间的取舍。

## 一条记录怎么更新

1. **分词和池化。** 将词映射到桶，统计每个桶出现的次数。桶权重为 `a[b] = count[b] / T`，其中 `T` 是词数。文档向量 `h = Σ a[b]E[b]` 等价于对每次词出现的向量取均值。空文本用零向量。
2. **分类与求导。** `z = hW + bias`，`g = softmax(z) − one_hot(label)`。分类头梯度为 `h[:, None] * g[None, :]`，文档梯度为 `W @ g`，用**更新前**的 `W` 计算。
3. **更新词向量。** 每个桶的梯度为 `a[b] * (W @ g)`。同一个词重复出现，或者不同词哈希碰撞，都要累加贡献。下面先聚合出唯一桶再更新。如果直接按可能重复的下标累加，可以用 `np.add.at`。[NumPy 累加说明](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.at.html)

## NumPy 实现

```python
from collections import Counter
from operator import index
import re
from zlib import crc32

import numpy as np


class OnlineTextClassifier:
    def __init__(self, num_classes, vocab_size=2**15, embed_dim=32, lr=0.1):
        if min(num_classes, vocab_size, embed_dim) <= 0:
            raise ValueError("class count, bucket count, and dimension must be positive")

        self.lr = lr
        self.table = np.random.default_rng(0).normal(0, 0.05, (vocab_size, embed_dim))
        self.weights = np.zeros((embed_dim, num_classes))
        self.bias = np.zeros(num_classes)

    def _encode(self, text):
        words = re.findall(r"[a-z0-9]+", text.lower())
        counts = Counter(crc32(word.encode("utf-8")) % len(self.table) for word in words)
        ids = np.fromiter(counts, dtype=np.intp)
        shares = np.fromiter(counts.values(), dtype=float)
        if shares.size:
            shares /= shares.sum()
        document = shares @ self.table[ids]
        return ids, shares, document

    def predict(self, text):
        _, _, document = self._encode(text)
        return int(np.argmax(document @ self.weights + self.bias))

    def observe(self, text, label):
        label = index(label)
        if not 0 <= label < len(self.bias):
            raise ValueError("label is outside the configured classes")
        ids, shares, document = self._encode(text)
        logits = document @ self.weights + self.bias
        shifted = logits - logits.max()
        exp_logits = np.exp(shifted)
        normalizer = exp_logits.sum()
        loss = np.log(normalizer) - shifted[label]

        grad_logits = exp_logits / normalizer
        grad_logits[label] -= 1
        grad_document = self.weights @ grad_logits

        self.weights -= self.lr * np.outer(document, grad_logits)
        self.bias -= self.lr * grad_logits
        self.table[ids] -= self.lr * shares[:, None] * grad_document
        return float(loss)


model = OnlineTextClassifier(2, vocab_size=32, embed_dim=4)
initial_table = model.table.copy()
assert np.isclose(model.observe("pear pear ripe", 1), np.log(2))
assert np.array_equal(model.table, initial_table)  # 第一步用初始化的零权重回传。
assert model.observe("pear pear ripe", 1) < np.log(2)
assert model.predict("pear pear ripe") == 1
assert not np.array_equal(model.table, initial_table)
table_before = model.table.copy()
assert np.isfinite(model.observe("", 0))
assert np.array_equal(model.table, table_before)

# 一个桶强制冲突，三个词的合计池化权重仍为 1。
collision = OnlineTextClassifier(2, vocab_size=1, embed_dim=4)
ids, shares, document = collision._encode("pear pear ripe")
np.testing.assert_array_equal(ids, [0])
np.testing.assert_allclose(shares, [1.0])
np.testing.assert_allclose(document, collision.table[0])
```

设一条文本有 `T` 次词出现、`U` 个不同的词桶、向量维度为 `D`、类别数为 `C`。分词和哈希按文本字符数计费，池化与词向量更新为 `O(UD)`，分类头为 `O(DC)`。模型内存为 `O(VD + DC)`，`V` 是固定桶数，与流中已经见过多少条记录无关。分桶和训练配置固定时才能重用已保存的模型。

**追问。** 流式评估按「先预测或记损失，再更新」进行。监控近期窗口的损失能看到漂移，数值代表各时间点更新前的模型。若要评估最终模型的泛化，单独保留一段未来数据。哈希二元词组可以补一点词序，长尾词桶的训练可讨论 Adagrad。

上一题见 [04 · U-Net 调试](04-unet-debugging.md)。
