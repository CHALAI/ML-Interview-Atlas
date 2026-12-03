# Google Interview Prep · 12 Find All Bad Pairs with runTest

[Related practice and self-checks](../study/01-algorithms.md#constrained-search-and-partitioning)

**Coding exercise · RS / PhD Intern · Hard.** Based on a single interview report dated November 27, 2025.

Treat each test item as a vertex and each bad pair as an undirected edge. `runTest(S)` returns `True` exactly when `S` contains no edge. The goal is to find **all** bad pairs while minimizing the number of queries. If the bad pairs are `(1,2)` and `(1,3)`, removing 1 and 2 after finding the first pair would cause you to miss the second. [Related hidden-graph query model by Angluin and Chen](https://doi.org/10.1016/J.JCSS.2007.06.006)

## Form groups with no internal bad pairs, then search between groups

1. **Form the groups.** Call the current group `group`. First try adding all remaining items at once. If the test fails, use binary search to find the longest prefix that can safely join the current group. Add that prefix, set aside the first conflicting item for a later group, and continue with the items after it. With the current group held fixed, once a prefix fails the test, every longer prefix fails too. Group the deferred items later and look for their edges in the next phase.
2. **Find the edges.** For each pair of groups `A, B`, test `A ∪ B`. Neither group contains an internal bad pair, so a failed test implies a cross-group edge. On failure, split the larger side in half and test each half with the other side. A successful test lets you skip that entire block. If both sides contain just one item, a failed test identifies a bad pair.

## Python implementation

```python
from itertools import combinations


def find_bad_pairs(items, run_test):
    """Return the bad pairs of distinct, hashable item IDs in either endpoint order."""
    remaining = list(items)
    groups = []

    while remaining:
        group = set()
        rejected = []
        start = 0
        while start < len(remaining):
            if run_test(group.union(remaining[start:])):
                group.update(remaining[start:])
                break

            # The prefix [start, lo) is safe to add. The prefix [start, hi) fails.
            lo, hi = start, len(remaining)
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if run_test(group.union(remaining[start:mid])):
                    lo = mid
                else:
                    hi = mid

            group.update(remaining[start:lo])
            rejected.append(remaining[lo])
            start = lo + 1

        groups.append(list(group))
        remaining = rejected

    bad_pairs = []

    def search_cross(left, right):
        if run_test(set(left).union(right)):
            return
        if len(left) == len(right) == 1:
            bad_pairs.append((left[0], right[0]))
        elif len(left) >= len(right):
            mid = len(left) // 2
            search_cross(left[:mid], right)
            search_cross(left[mid:], right)
        else:
            mid = len(right) // 2
            search_cross(left, right[:mid])
            search_cross(left, right[mid:])

    for left, right in combinations(groups, 2):
        search_cross(left, right)

    return bad_pairs


hidden = {frozenset((1, 2)), frozenset((1, 3))}

def run_test(subset):
    return all(not (pair <= subset) for pair in hidden)

assert {frozenset(pair) for pair in find_bad_pairs(range(1, 5), run_test)} == hidden
assert find_bad_pairs(range(1, 5), lambda subset: True) == []
hidden = {frozenset((1, 2)), frozenset((2, 3)), frozenset((1, 3)), frozenset((4, 5))}
assert {frozenset(pair) for pair in find_bad_pairs(range(1, 7), run_test)} == hidden
```

**Why does this take `O(1 + K log N)` queries?** Let `K` be the total number of bad pairs. Each time you set aside a conflicting item for a later group, charge that binary search to one bad edge between the item and the current group. Once a group is complete, its members are removed from the grouping process, so each edge is charged at most once. Every item in a later group was rejected by each earlier group. As a result, there is at least one bad edge between any two groups, so there are at most `K` group pairs. In the edge-finding phase, the search splits only candidate blocks that still contain a bad edge, and each bad edge goes through at most `O(log N)` levels. This bound counts oracle calls only. Building the sets and running the oracle take additional time.

**How can you check the result?** Build a small graph with a triangle, two disjoint edges, and an isolated vertex, then compare the result with testing every pair individually. Pairwise testing always takes `N(N−1)/2` queries and is also an option when bad edges are dense. With the stated meaning of oracle success and failure, each bad pair belongs to exactly one search path within exactly one pair of groups.

See the previous problem, [11 · Sum the Elements of Constant-Step Subarrays](11-sum-good-subarrays.md).
