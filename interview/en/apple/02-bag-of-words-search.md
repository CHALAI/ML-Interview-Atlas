# Apple Interview Prep · 02 Bag-of-Words Similarity Search

[Related practice and self-checks](../study/02-ml-foundations.md#3-from-similarity-ranking-to-learning-embeddings)

**MLE · Medium · phone screen**. The source labels this as a single report dated 2026-05-05.

## Problem and Conventions

Using only the Python standard library, build a bag-of-words (BoW) representation from a corpus and return the top `top_k` pairs of `(document index, score)` in descending order of cosine similarity to the query. Indices start at 0. Break ties by placing the lower index first.

Lowercase the text, then use `[a-z0-9]+` to extract runs of English letters and digits. Build the vocabulary from the corpus alone and assign column indices in lexicographic order. Each vector stores term counts and skips out-of-vocabulary (OOV) terms. Cosine similarity is the dot product divided by the product of the two L2 norms, so scaling all counts in a vector leaves the score unchanged. By convention, a zero vector on either side yields a search score of `0.0`. This covers empty text and queries made entirely of OOV terms. Return an empty list if `top_k <= 0` or the corpus is empty.

Work through an example by hand to distinguish term frequency from cosine similarity. For the query `coffee`, both `"coffee tea tea"` and `"coffee"` contain one occurrence of coffee. Their cosine similarities are `1/√5` and `1`, respectively, because the extra occurrences of tea increase the first document’s norm.

## Python Implementation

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

## Complexity

Let `D` be the number of documents, `V` the vocabulary size, and `C` and `Q` the total character counts of the corpus and query, respectively.

- Building the vocabulary scans the entire corpus in `O(C + D)` time. Sorting the vocabulary takes `O(V log V)` term comparisons.
- Vectorizing the documents scans the corpus again and initializes a zero vector of length `V` for each document, for a total of `O(C + D + DV)` time. Vectorizing the query takes `O(Q + V)` time.
- Scoring with dense cosine similarity takes `O(DV)` time. Sorting the scores takes `O(D log D)` time in the worst case.
- Vectorizing one document at a time keeps only the current document vector. The vocabulary, vectors, and ranked results together occupy `O(V + D)` storage units. The token list also temporarily holds all tokens in the current text, so its additional space depends on the longest individual document or query.

## Interview Follow-ups

- **Bag-of-words limitations.** A bag of words preserves only term counts, so changing word order yields the same vector. In this exercise, `dog` and `dogs` occupy different columns. Add adjacent word pairs when you need phrase matching.
- **Sparse vectors.** Store only nonzero entries in a dictionary that maps terms to counts. After precomputing the document L2 norms, compute the dot product by iterating through the smaller dictionary and looking up the weights of shared terms.
- **Inverted index.** For each term, store the documents that contain it and their weights. At query time, accumulate dot products by scanning the posting lists for the query terms. If fewer than `top_k` documents have positive scores, fill the remaining positions with zero-score documents in index order to preserve the original ranking rule.
- **Repeated queries.** Keep the vocabulary, sparse document vectors, and norms in a single index. Each query only needs to build its own vector. When adding documents and recomputing TF-IDF, update term document frequencies and index weights in the same version.
- **TF-IDF.** Multiply term frequency by `log((D+1)/(df+1))+1`, where `df` is the number of documents containing that term. This lowers the relative weight of common terms. You can still score the resulting vectors with cosine similarity.

See the previous problem, [01 · Kubernetes Service Filtering and Dependency Chains](01-kubernetes-service-dependencies.md).
