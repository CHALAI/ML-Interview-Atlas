# Google Interview Prep · 11 Sum the Elements of Constant-Step Subarrays

[Related practice and self-checks](../study/01-algorithms.md#sliding-windows-runs-and-rings)

**Coding exercise · MLE L5 · Medium.** Based on a single interview report dated February 8, 2026.

Given an array of integers, find all contiguous subarrays whose adjacent differences are either all `+1` or all `-1`, and add up the element sums of those subarrays. A single element always qualifies. Count each subarray once per index range. For `[3,5,6,7,6]`, the answer is **82**. The subarray `[6,7,6]` changes direction, so it does not count even though both differences have absolute value 1.

## Compute contributions by right endpoint

Keep track of `count`, the number of qualifying subarrays ending at the current element, and `ending_sum`, the sum of their element sums. When you read the next element `x`, update both values based on the new difference.

- **The difference is ±1 and matches the previous difference.** Extend every qualifying subarray from the previous position with `x`, and add the singleton `[x]`. First apply `count += 1`, then apply `ending_sum += count * x`.
- **The difference is ±1 and starts a new run or changes direction.** Only the singleton `[prev]` from the previous position can extend. The qualifying subarrays are `[prev, x]` and `[x]`, with a combined sum of `prev + 2*x`.
- **The difference is neither +1 nor −1.** Only `[x]` qualifies.

Each subarray has exactly one right endpoint. Add `ending_sum` across all positions, and every qualifying subarray, including each singleton, is counted once. In the example, the contributions in endpoint order are `3, 5, 17, 38, 19`.

## Python implementation

```python
def sum_good_subarrays(arr: list[int]) -> int:
    if not arr:
        return 0

    prev = arr[0]
    previous_step = 0
    count = 1
    ending_sum = total = prev

    for i in range(1, len(arr)):
        x = arr[i]
        step = x - prev

        if step not in (-1, 1):
            count = 1
            ending_sum = x
        else:
            if step != previous_step:
                count = 1
                ending_sum = prev
            count += 1
            ending_sum += count * x

        total += ending_sum
        prev, previous_step = x, step

    return total


assert sum_good_subarrays([3, 5, 6, 7, 6]) == 82
assert sum_good_subarrays([1, 2, 3]) == 20
assert sum_good_subarrays([3, 2, 1]) == 20
assert sum_good_subarrays([1, 2, 1]) == 10
assert sum_good_subarrays([-2, -1, -1]) == -7
assert sum_good_subarrays([0, -1, 0, -1]) == -5
assert sum_good_subarrays([]) == 0
```

The algorithm takes `O(N)` time and `O(1)` extra space. After writing it, test `[1,2,1]` to check that the state resets at a change in direction. Then test repeated values to check a difference of 0. If the problem allows `+1` and `−1` to occur in the same subarray, any absolute difference of 1 extends the existing subarrays, so a direction change requires no reset. The same `[1,2,1]` example gives 10 under the constant-step rule and 14 when directions can mix.

See the previous problem, [10 · Cut a Necklace to Split D and R Evenly](10-necklace-equal-halves.md).
