# TikTok 面试备考 · 03 数组中的第 K 大元素

[同类练习与自测](../study/01-algorithms.md#top-k选择和贪心)

**MLE · Medium · phone screen**。材料标为单次报告，日期为 2026-10-13，出现在 TikTok Ads / Search 面试。题设禁用堆，只需找到第 `k` 大的值。重复值也占名次，例如 `[8, 8, 3]` 的第 2 大仍是 8。开写前确认能否原地修改数组，以及线性时间要求是期望还是最坏情况。[LC 215](https://leetcode.com/problems/kth-largest-element-in-an-array/)

## 随机三路 Quickselect

把搜索区间写成半开区间 `[lo, hi)`，目标下标始终是按降序排列后的 `k - 1`。选一个随机枢轴，把区间原地分成大于、等于、小于枢轴的三段。只继续处理包含目标的那一段。目标落在等值段就直接返回，避免对重复值反复分区。

三路扫描中，`[lo, greater_end)` 是大于枢轴的值，`[greater_end, i)` 是等值，`[i, smaller_start)` 尚未分类，`[smaller_start, hi)` 是小于枢轴的值。把小值与右边交换后，留在 `i` 继续检查换回来的元素。

```python
from random import Random


def kth_largest(nums: list[int], k: int, *, seed: int | None = None) -> int:
    """返回第 k 大元素，原地重排 nums。"""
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
                # 从右边换来的值还没检查，先不移动 i。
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

## 能做得更好吗？

- **期望 `O(n)`。** 随机枢轴有至少约一半的概率落在中间一半的名次里，此时剩余区间最多约为原大小的 `3/4`。达到一次这样的收缩平均只需常数轮，总扫描量是几何级数。若连续遇到极端枢轴，每轮只少一个元素，最坏为 `O(n²)`。上面的迭代版额外空间为 `O(1)`。
- **最坏 `O(n)`。** 用 BFPRT 的中位数的中位数选枢轴：每 5 个元素一组，递归找各组中位数的中位数。忽略常数个边界元素，至少约 30% 的元素不大于它，至少约 30% 不小于它。因此三路分区后，若还需继续，较大的一侧至多约为 `7n/10`。递推式 `T(n) ≤ T(⌈n/5⌉) + T(7n/10 + O(1)) + O(n)` 给出最坏线性时间。[BFPRT · Time Bounds for Selection](https://people.csail.mit.edu/rivest/pubs/BFPRT73.pdf)
- **值域小时也可计数。** LC 215 的值域是 `[-10⁴, 10⁴]`。若允许开值域大小为 `R` 的计数表，从大到小累加频次，首次达到 `k` 时返回对应值，时间 `O(n + R)`，空间 `O(R)`。面试里先确认值域是否固定。[LC 215 约束](https://leetcode.com/problems/kth-largest-element-in-an-array/)

上一题见 [02 · K 个一组反转链表](02-reverse-nodes-k-group.md)。
