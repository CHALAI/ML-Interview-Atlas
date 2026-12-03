# Google Interview Prep · 05 Top-K Frequent Keys in Large Logs

[Related practice and self-checks](../study/01-algorithms.md#top-k-selection-and-greedy-algorithms)

**SWE / MLE · Medium**. The interview reports list the frequency as Medium. The latest recorded appearance was 2026-07-19, and the problem appeared in phone interviews and onsite coding rounds.

Given an integer array or a log, return the `K` keys with the highest frequency. For a log, first confirm whether the keys are users, IP addresses, or words and whether ties at rank `K` can be broken arbitrarily. For example, if the message counts are `A:3, B:1, C:1` and `K=2`, either `[A,B]` or `[A,C]` is valid when either tied key can be chosen. [LC 347](https://leetcode.com/problems/top-k-frequent-elements/)

## Three Approaches

Scan the input and count keys in a hash table. For `N` records with `U` distinct keys, counting takes `O(N)` time on average and `O(U)` space. The table below gives the costs after counting.

| Method | How it works | Cost |
| --- | --- | --- |
| Min-heap of size `K` | The heap root is the least frequent selected key. Scan the count table and replace the root whenever you find a more frequent key. | `O(U log(K+1))` time and `O(K)` extra space |
| Randomized Quickselect | Turn the count table into an array and partition it three ways by frequency to find the cutoff for the top `K` keys. | Expected `O(U)` time and worst-case `O(U²)` time |
| Bucket sort | Use frequencies as bucket indices, then collect `K` keys from highest frequency to lowest. | `O(N+U)` time and extra space. Ordinary merge sort by frequency takes `O(U log U)` time. |

## Python Implementation · Count, Then Select With a Heap

The practice implementation returns keys in descending frequency order. When frequencies tie, the key that appeared first takes precedence. The heap uses integer sequence numbers to break ties, so keys only need to be hashable.

```python
from collections import Counter
from heapq import heappush, heapreplace


def top_k_frequent(records, k):
    if k < 0:
        raise ValueError("k must be nonnegative")
    if k == 0:
        return []
    counts = Counter(records)
    if k > len(counts):
        raise ValueError("k exceeds the number of distinct keys")

    selected = []
    for order, (key, frequency) in enumerate(counts.items()):
        candidate = (frequency, -order, key)
        if len(selected) < k:
            heappush(selected, candidate)
        elif candidate[:2] > selected[0][:2]:
            heapreplace(selected, candidate)
    return [key for _, _, key in sorted(selected, reverse=True)]


assert top_k_frequent(iter("ABACA"), 2) == ["A", "B"]
assert top_k_frequent(["z", 7, 7, "z"], 2) == ["z", 7]
assert top_k_frequent([], 0) == []
```

## Follow-ups on Large Files and Distributed Processing

- **The file is large, but the count table fits in memory.** Count records one line at a time, then scan the count table to build the heap. If queries must be available after every arriving record, the heap must support updating the frequencies of existing keys.
- **The count table also exceeds memory.** Use an external sort by key. Scan the sorted records and combine counts for identical keys while maintaining a heap of size `K`.
- **Compute exact results across multiple machines.** Hash by key so that all records for a key land on the same shard. Have each shard count its records in full, then select its local top `K`. Combine the candidates and pick the global top `K`. If ties must be resolved deterministically, use the same rule on every shard. For example, to rank tied keys by their first occurrence in the global log, retain that position alongside each count. If the input is partitioned into file chunks, merge counts for each key across shards before taking the top `K`. Suppose each of two shards has a different local winner that occurs only 5 times, while `X` occurs 4 times on each shard. Then `X` ranks first globally. If approximate results are acceptable, estimate frequencies with a Count-Min Sketch and track candidate keys separately.

[Previous problem · 03 Number of Islands](03-number-of-islands.md)
