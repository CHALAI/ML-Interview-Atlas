# TikTok Interview Practice · 03 Kth Largest Element in an Array

[Related practice and self-checks](../study/01-algorithms.md#top-k-selection-and-greedy-algorithms)

**MLE · Medium · Phone screen.** The practice material cites one report dated 2026-10-13 from a TikTok Ads / Search interview. The problem rules out heaps and asks for the kth largest value. Duplicates count toward the rank. For example, the second largest value in `[8, 8, 3]` is 8. Before coding, confirm whether you can modify the array in place and whether the linear-time requirement is in expectation or in the worst case. [LC 215](https://leetcode.com/problems/kth-largest-element-in-an-array/)

## Randomized Three-Way Quickselect

Write the search interval as the half-open range `[lo, hi)`. The target index is always `k - 1` in descending order. Choose a random pivot and partition the interval in place into values greater than, equal to, and less than the pivot. Continue only in the partition that contains the target. If the target falls in the equal partition, return the pivot immediately to avoid repartitioning duplicates.

During the three-way scan, `[lo, greater_end)` contains values greater than the pivot, `[greater_end, i)` contains equal values, `[i, smaller_start)` is unclassified, and `[smaller_start, hi)` contains values less than the pivot. When you swap a smaller value with an element on the right, keep `i` in place to inspect the incoming element.

```python
from random import Random


def kth_largest(nums: list[int], k: int, *, seed: int | None = None) -> int:
    """Return the kth largest element and reorder nums in place."""
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")

    rng = Random(seed)
    target = k - 1
    lo, hi = 0, len(nums)

    while True:
        pivot = nums[rng.randrange(lo, hi)]
        greater_end, i, smaller_start = lo, lo, hi
        while i < smaller_start:
            value = nums[i]
            if value > pivot:
                nums[greater_end], nums[i] = nums[i], nums[greater_end]
                greater_end += 1
                i += 1
            elif value < pivot:
                smaller_start -= 1
                nums[i], nums[smaller_start] = nums[smaller_start], nums[i]
                # Keep i in place so the value swapped in from the right gets checked.
            else:
                i += 1

        if target < greater_end:
            hi = greater_end
        elif target >= smaller_start:
            lo = smaller_start
        else:
            return pivot


assert kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4, seed=0) == 4
assert kth_largest([8, 8, 3], 2, seed=1) == 8
assert kth_largest([-2, 7, 7, 1], 1, seed=2) == 7
assert kth_largest([-2, 7, 7, 1], 4, seed=3) == -2
assert kth_largest([6, 6, 6, 6], 3, seed=4) == 6
```

## Can We Do Better?

- **Expected `O(n)`.** A random pivot has at least roughly a one-half chance of landing in the middle half of the ranks, leaving at most about `3/4` of the original interval. It takes a constant number of rounds on average to get a reduction of this size, so the total scan work is bounded by a geometric series. A run of extreme pivots can eliminate just one element each round, for a worst case of `O(n²)`. The iterative implementation above uses `O(1)` extra space.
- **Worst-case `O(n)`.** Choose the pivot using BFPRT's median of medians. Split the elements into groups of five and recursively find the median of the group medians. Ignoring a constant number of boundary elements, at least about 30% of the elements are at most the pivot and at least about 30% are at least the pivot. If another round is needed after the three-way partition, the larger side contains at most about `7n/10` elements. The recurrence `T(n) ≤ T(⌈n/5⌉) + T(7n/10 + O(1)) + O(n)` gives worst-case linear time. [BFPRT · Time Bounds for Selection](https://people.csail.mit.edu/rivest/pubs/BFPRT73.pdf)
- **Counting for a small value range.** LC 215 bounds values to `[-10⁴, 10⁴]`. If a frequency table spanning `R` values is allowed, accumulate counts from largest to smallest and return the value at which the cumulative count first reaches `k`. This takes `O(n + R)` time and `O(R)` space. Confirm in the interview whether the range is fixed. [LC 215 constraints](https://leetcode.com/problems/kth-largest-element-in-an-array/)

For the previous exercise, see [02 · Reverse Nodes in K-Group](02-reverse-nodes-k-group.md).
