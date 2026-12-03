# Google 面试备考 · 05 大日志中的 Top-K 高频键

[同类练习与自测](../study/01-algorithms.md#top-k选择和贪心)

**SWE / MLE · Medium**。材料记录频次为 Medium，最近一次为 2026-07-19，出现在电面和 onsite coding。

给定整数数组或日志，返回出现次数最多的 `K` 个键。日志题先确认取用户、IP 还是单词，以及第 `K` 名并列时能否任选。例：发言计数为 `A:3, B:1, C:1`，`K=2`，允许并列任选时返回 `[A,B]` 或 `[A,C]`。[LC 347](https://leetcode.com/problems/top-k-frequent-elements/)

## 三种做法

先用哈希表扫描并计数。设有 `N` 条记录、`U` 个不同的键，计数平均耗时 `O(N)`、空间 `O(U)`。下面只列计数后的开销。

| 方法 | 怎么做 | 时间 |
| --- | --- | --- |
| 大小为 `K` 的最小堆 | 堆顶是入选键中频次最低的。遍历计数表，遇到更高频的键就替换堆顶 | `O(U log(K+1))`，额外空间 `O(K)` |
| 随机 Quickselect | 把计数表转成数组，按频次三路划分，定位前 `K` 名的分界点 | 期望 `O(U)`，最坏 `O(U²)` |
| 桶排序 | 以频次为桶号，从高到低收集 `K` 个键 | 时间和额外空间均为 `O(N+U)`。普通归并排序按频次排序需 `O(U log U)` 时间 |

## Python 实现 · 计数后取堆

练习版按频次从高到低返回。频次并列时，先出现的键优先。堆用整数序号消除并列，键本身只需可哈希。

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

## 大文件和分布式追问

- **文件大，计数表放得下。** 逐行累加，读完再扫计数表建堆。如果要求每条日志到达后都能查询，堆需要支持更新已有键的频次。
- **计数表也放不下。** 按键外部排序，顺序扫描并合并相同键的计数，同时维护大小为 `K` 的堆。
- **多机精确计算。** 按键哈希，让每个键的全部记录归同一分片。各片先完整计数，再取本地 Top-K，汇总候选后取全局 Top-K。需要固定处理并列时，各片使用同一套规则。例如按全局日志的首次出现位置排序，就把该位置与计数一起保留。若按文件切片，先跨片合并同一个键的计数再截断。比如两片各有一个只出现 5 次的本地冠军，`X` 在两片各出现 4 次，`X` 才是全局第一。若允许近似，可以用 Count-Min Sketch 估频，另维护候选键。

上一题见 [03 · 岛屿数量](03-number-of-islands.md)。
