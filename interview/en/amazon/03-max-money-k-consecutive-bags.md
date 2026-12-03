# Amazon Interview Prep · 03 Maximum Money in K Consecutive Bags

[Related practice and self-checks](../study/01-algorithms.md#time-boundaries-and-interval-queries)

**SWE / MLE · Medium · Online assessment.** The source material rates this question as moderately frequent, with the latest report dated September 30, 2026. The exercise gives you nonoverlapping closed intervals `[start, end]`. Each position in an interval holds a nonnegative integer amount `money` of at most `10⁶`, and positions in gaps hold zero. Choose exactly `k` consecutive integer positions on the infinite number line and find the maximum total, then return it modulo `10⁹ + 7`. There are up to `2 × 10⁵` intervals. Positions and `k` can be as large as `10⁹`.

## Sparse prefix sums

Convert each interval to the half-open range `[start, end + 1)`. Sort the intervals and record how much money lies before each one. A full interval contributes `(end_exclusive - start) * money`. Let `P(t)` be the total at positions `< t`. Use binary search to find the last interval whose start is strictly less than `t`. Add the portion of that interval covered by the prefix to the sum over the complete intervals before it. The window `[x, x + k)` contains `P(x + k) - P(x)`. The same formula gives the correct prefix value when an endpoint lands in a gap.

**Why are there only two kinds of candidate starts?** Let `v(i)` be the amount at position `i` and `F(x)` the sum of the window starting at `x`. Shifting one position right changes the sum by `F(x+1) - F(x) = v(x+k) - v(x)`. If the optimum is positive, an optimal window must intersect at least one position with money, so there is a leftmost optimal start `x`. The shift into `x` strictly increases the sum, and the next shift increases it by at most zero. Subtracting the latter change from the former gives `v(x) - v(x-1) + v(x+k-1) - v(x+k) > 0`. At least one of the two differences is positive. If the first is positive, `x` starts an interval. If the second is positive, `x+k-1` is the inclusive end of an interval. It is enough to try each interval's `start` and `end_exclusive - k`. If the optimum is zero, the initial `best=0` already gives the correct result.

```python
from bisect import bisect_left


def calculateMaximumConsecutiveSum(k: int, segment: list[list[int]]) -> int:
    mod = 10**9 + 7
    intervals = sorted((start, end + 1, money) for start, end, money in segment)
    starts = [start for start, _, _ in intervals]
    prefix = [0]
    for start, stop, money in intervals:
        prefix.append(prefix[-1] + (stop - start) * money)

    def money_before(position: int) -> int:
        index = bisect_left(starts, position) - 1
        if index < 0:
            return 0
        start, stop, money = intervals[index]
        return prefix[index] + (min(position, stop) - start) * money

    best = 0
    for start, stop, _ in intervals:
        for left in (start, stop - k):
            best = max(best, money_before(left + k) - money_before(left))
    return best % mod


assert calculateMaximumConsecutiveSum(5, [[1, 4, 2], [6, 6, 5], [7, 7, 7], [9, 10, 1]]) == 16
assert calculateMaximumConsecutiveSum(3, [[1, 1, 4], [10**9, 10**9, 6]]) == 6
assert calculateMaximumConsecutiveSum(10, [[5, 5, 3], [6, 7, 2]]) == 7
assert calculateMaximumConsecutiveSum(1001, [[1, 1000, 10**6], [2000, 3000, 10**6]]) == 999_993
assert calculateMaximumConsecutiveSum(2, [[1, 3, 2], [4, 4, 9]]) == 11
```

The first example's optimal window is `[3, 8)`, which contains an empty bag at position 5. The last example starts at position 3, inside the first interval, and catches solutions that try only the start of each interval. Sorting and binary searches take `O(n log n)` time, with `O(n)` space. Compare all window totals before taking the modulus. In the modulus test, `1,001,000,000` is larger than `1,000,000,000` and has a smaller remainder. The total in any window is at most `10¹⁵`, so use 64-bit integers for multiplication and accumulation in C++ or Java.

Previous exercise → [02 · AI-Assisted Repository Debugging](02-ai-assistant-repo-bug-fix.md).
