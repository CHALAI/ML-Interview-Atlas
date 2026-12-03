# Google 面试备考 · 11 单调步长子数组的元素和

[同类练习与自测](../study/01-algorithms.md#滑动窗口连续段与环)

**编程练习 · MLE L5 · Medium**。材料标为单次报告，日期为 2026-02-08。

给定整数数组，找出所有相邻差全为 `+1` 或全为 `-1` 的连续子数组，累加每个子数组的元素和。单元素总是合法，每个子数组按下标范围计一次。例：`[3,5,6,7,6]` 的答案是 **82**。`[6,7,6]` 虽然每步绝对值都是 1，中途换了方向，因此不计入。

## 按右端点算贡献

维护以当前元素结尾的合法子数组数量 `count`，以及它们的元素和之和 `ending_sum`。读到新元素 `x` 时：

- **步长和前一步相同，且为 ±1。** 上一位置的全部合法子数组都能续上 `x`，再加单元素 `[x]`。因此先令 `count += 1`，再令 `ending_sum += count * x`。
- **步长为 ±1，但方向变了，或刚开始走这段。** 上一位置只有单元素 `[prev]` 能续上，结果是 `[prev, x]` 和 `[x]`，合计 `prev + 2*x`。
- **步长不为 ±1。** 只剩 `[x]`。

每个子数组都有唯一右端点。把每个位置的 `ending_sum` 累加即可，单元素也自然只算一次。例子每个右端点的贡献依次为 `3, 5, 17, 38, 19`。

## Python 实现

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

时间 `O(N)`，额外空间 `O(1)`。写完先用 `[1,2,1]` 检查转向处是否重置，再用重复值检查差为 0 的情况。如果题意允许任意 `+1` 和 `−1` 混合，只要绝对差为 1 就能续上原有区间，此时转向无需重置。用同一个 `[1,2,1]` 验证两种口径分别得到 10 和 14。

上一题见 [10 · 切开项链，平分 D 和 R](10-necklace-equal-halves.md)。
