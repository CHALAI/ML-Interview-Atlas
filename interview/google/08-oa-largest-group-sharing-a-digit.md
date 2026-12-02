# Google 面试备考 · 08 共享同一数字的最大组

**SWE Early Career / NG · OA · Easy**。材料记录频次为 Medium，最近一次为 2026-05-07。

给定长度最多为 100 的整数数组，每个元素都在 `10–99` 之间。选出尽可能多的元素，使它们的十进制表示都含有**同一个数字**，返回选中的元素个数。数组里重复出现的值按下标分别计数，个位的 `0` 也可以作为公共数字。

- `[52, 25, 55, 11, 34] → 3`，`52`、`25`、`55` 都含有 `5`。
- `[11, 21, 31, 41, 16, 17, 18, 34, 57] → 7`，前七个元素都含有 `1`。

## 解法

用 10 个计数器。对每个元素用 `divmod(num, 10)` 拆出十位和个位。如果两位相同，比如 `55`，只给数字 `5` 加一次。遇到另一个 `55` 时再加一次。

固定公共数字 `d` 后，可以选入所有含 `d` 的元素，这正是 `counts[d]`。每个合法组都对应至少一个这样的 `d`，所以答案是这 10 个计数中的最大值。时间 `O(n)`，额外空间 `O(1)`。

如果给共享任意数字的元素连边，并查集（DSU）求出的是连通分量。`[12, 23, 34]` 中，`12` 和 `23` 共享 `2`，`23` 和 `34` 共享 `3`，三个数因此连成大小为 `3` 的分量。三者的数位交集为空，实际最大组只有 `2` 个元素。

## Python 实现

```python
def largest_group_sharing_a_digit(nums: list[int]) -> int:
    counts = [0] * 10
    for num in nums:
        tens, ones = divmod(num, 10)
        counts[tens] += 1
        if ones != tens:
            counts[ones] += 1
    return max(counts)


assert largest_group_sharing_a_digit([52, 25, 55, 11, 34]) == 3
assert largest_group_sharing_a_digit([11, 21, 31, 41, 16, 17, 18, 34, 57]) == 7
assert largest_group_sharing_a_digit([12, 23, 34]) == 2
assert largest_group_sharing_a_digit([10, 20, 20, 33]) == 3
assert largest_group_sharing_a_digit([55]) == 1
assert largest_group_sharing_a_digit([]) == 0
```

上一题见 [07 · 一维棋盘收金币](07-oa-collect-coins.md)。
