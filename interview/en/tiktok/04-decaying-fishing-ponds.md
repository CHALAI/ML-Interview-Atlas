# TikTok Interview Practice · 04 Maximum Catch from Diminishing-Return Fishing Ponds

[Related practice and self-checks](../study/01-algorithms.md#top-k-selection-and-greedy-algorithms)

**RS · Medium.** The practice material cites one technical screen report dated 2026-10-09.

Pond `i` currently yields `M[i]` fish per hour. After each hour of fishing, only the chosen pond's yield for the next hour drops by 1. Given `K` total hours, return the exact maximum catch as an integer. Confirm whether yields can be negative. Here `M[i]` and `K` are nonnegative integers, yields bottom out at 0, and any hours left after all ponds are exhausted contribute 0 fish. [LC 1648 · Sell Diminishing-Valued Colored Balls](https://leetcode.com/problems/sell-diminishing-valued-colored-balls/)

## From Hour-by-Hour Greedy Selection to Summing by Level

A pond with initial yield `m` offers the sequence `m, m−1, …, 1`. Before taking any yield, you have to take all earlier terms in that sequence. Each pond's largest remaining yield is at the head of its sequence. Choosing the highest current head therefore takes the largest remaining yield overall while satisfying the prefix constraint for every pond. A max heap can simulate this process directly.

Sort initial yields in descending order. Suppose `c` ponds now have the same yield `high`, and the next pond that has yet to join them has yield `low`. The `c` ponds will contribute one round at each yield from `high` down to `low+1`, for a total of `c × (high−low)` picks. If there are too few hours left for this, use `divmod(K, c)` to get `q` complete rounds and `r` additional picks. The complete rounds cover `high` through `high−q+1`, and the remaining `r` picks each yield `high−q` fish. If adjacent yields are equal, this level takes zero hours and the ponds are processed together in later rounds.

For `M=[90,100], K=100`, first take yields `100` through `91` for `955` fish. During the remaining 90 hours, the two ponds alternate at each yield from `90` through `46` for `6,120` fish. The total is **7,075**.

## Python Implementation

```python
from heapq import heapify, heappop, heappush


def max_fish_heap(initial, hours):
    heap = [-amount for amount in initial if amount > 0]
    heapify(heap)
    total = 0
    for _ in range(hours):
        if not heap:
            break
        caught = -heappop(heap)
        total += caught
        if caught > 1:
            heappush(heap, 1 - caught)
    return total


def max_fish(initial, hours):
    levels = sorted(initial, reverse=True) + [0]
    total = 0
    for active in range(1, len(levels)):
        high, low = levels[active - 1], levels[active]
        used = min(hours, active * (high - low))
        rounds, remainder = divmod(used, active)
        total += active * rounds * (2 * high - rounds + 1) // 2
        total += remainder * (high - rounds)
        hours -= used
        if hours == 0:
            break
    return total


assert max_fish([90, 100], 100) == max_fish_heap([90, 100], 100) == 7075
assert max_fish([4, 4, 2], 3) == 11   # One complete round, then one pond at the next yield.
assert max_fish([2, 1], 20) == 4      # The remaining hours yield zero after depletion.
assert max_fish([0, 0], 5) == 0
assert max_fish([7], 0) == 0
assert max_fish([], 10) == 0
for amounts in ([1, 3, 7], [4, 4, 4], [9, 0, 4, 1]):
    for hours in range(sum(amounts) + 2):
        assert max_fish(amounts, hours) == max_fish_heap(amounts, hours)
```

Let `L = min(K, sum(M))`. The heap takes `O(N + L log(N+1))` time. After sorting, the second implementation scans at most `N` levels and performs a constant number of arithmetic operations per level. It takes `O(N log N)` time, independent of `K`. Both implementations use `O(N)` extra space.

**Threshold follow-up.** For `t ≥ 1`, there are `Σ max(M[i]−t+1, 0)` available picks with yields of at least `t`. This count is nonincreasing in `t`. For `L > 0`, use binary search to find the threshold `t` equal to the `L`th largest yield. Take all terms strictly above `t` and sum them as arithmetic sequences, then take enough terms equal to `t` to reach `L`. This takes `O(N log(1+max(M)))` time without sorting.

For the previous exercise, see [03 · Kth Largest Element in an Array](03-kth-largest-quickselect.md).
