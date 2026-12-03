# Apple Interview Prep · 05 Online Text Classification and Word Embedding Updates

[Related practice and self-checks](../study/02-ml-foundations.md#3-from-similarity-ranking-to-learning-embeddings)

**MLE · Medium · phone screen**. The source identifies this as a single report dated 2025-12-11.

The exercise uses labeled texts that arrive one at a time. Labels are integer IDs in a predefined range, and each training record is read once. `predict(text)` returns the class. `observe(text, label)` returns the **cross-entropy before the update** and immediately takes one SGD step. The model starts without a prebuilt vocabulary and hashes each word deterministically into a fixed bucket, even on its first occurrence. Words that collide share the same parameter row. The number of buckets trades off memory use against collisions.

## Updating on one record

1. **Tokenization and pooling.** Map words to buckets and count the occurrences in each bucket. The bucket weight is `a[b] = count[b] / T`, where `T` is the number of tokens. The document vector `h = Σ a[b]E[b]` is equivalent to averaging the embedding for every token occurrence. Use the zero vector for empty text.
2. **Classification and differentiation.** `z = hW + bias` and `g = softmax(z) − one_hot(label)`. The classifier head gradient is `h[:, None] * g[None, :]`, and the document gradient is `W @ g`, computed with `W` **before the update**.
3. **Embedding update.** The gradient for each bucket is `a[b] * (W @ g)`. Sum the contributions from repeated words and from distinct words that hash to the same bucket. The implementation first aggregates by unique bucket, then applies the update. To accumulate directly using indices that may repeat, use `np.add.at`. [NumPy documentation on accumulation](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.at.html)

## NumPy implementation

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
assert np.array_equal(model.table, initial_table)  # The first step backpropagates through weights initialized to zero.
assert model.observe("pear pear ripe", 1) < np.log(2)
assert model.predict("pear pear ripe") == 1
assert not np.array_equal(model.table, initial_table)
table_before = model.table.copy()
assert np.isfinite(model.observe("", 0))
assert np.array_equal(model.table, table_before)

# One bucket forces collisions. The three tokens still have a total pooling weight of 1.
collision = OnlineTextClassifier(2, vocab_size=1, embed_dim=4)
ids, shares, document = collision._encode("pear pear ripe")
np.testing.assert_array_equal(ids, [0])
np.testing.assert_allclose(shares, [1.0])
np.testing.assert_allclose(document, collision.table[0])
```

Let `T` be the number of token occurrences in one text, `U` the number of distinct buckets it hits, `D` the embedding dimension, and `C` the number of classes. Tokenization and hashing scale with the number of characters in the text. Pooling and embedding updates take `O(UD)`, and the classifier head takes `O(DC)`. The model uses `O(VD + DC)` memory, where `V` is the fixed bucket count. Memory use is independent of how many records the stream has processed. Reuse a saved model with the same hashing and training configuration.

**Follow-up.** In streaming evaluation, predict or record the loss first, then update. The loss over a recent window can reveal drift because each value describes the model before its update at that point in time. To evaluate how well the final model generalizes, hold out a separate period of future data. Hashed word bigrams can capture some word order, and Adagrad is an option to discuss for training long-tail word buckets.

See the previous problem, [04 · U-Net Debugging](04-unet-debugging.md).
