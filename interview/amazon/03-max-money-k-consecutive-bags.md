# Amazon 面试备考 · 03 连续 K 个钱袋的最大金额

[同类练习与自测](../study/01-algorithms.md#时间边界和区间查询)

**SWE / MLE · Medium · OA**。材料标为中频，最近记录为 2026-09-30。练习给定互不重叠的闭区间 `[start, end]`，每个位置的 `money` 为不超过 `10⁶` 的非负整数，空档的值为 0。从无限数轴取恰好 `k` 个连续整数位置，求最大总金额，最后对 `10⁹ + 7` 取模。区间数最多 `2 × 10⁵`，位置和 `k` 都可达 `10⁹`。

## 稀疏前缀和

区间转成左闭右开的 `[start, end + 1)`。排序后记录每段之前的总金额，整段贡献为 `(end_exclusive - start) * money`。令 `P(t)` 为位置 `< t` 的总金额。二分找起点严格小于 `t` 的最后一段，加上它之前的完整段和它被覆盖的那一部分。窗口 `[x, x + k)` 的金额就是 `P(x + k) - P(x)`，窗口端点落在空档时自然得到正确的前缀值。

**候选起点为何只有两种？** 令 `v(i)` 为位置 `i` 的金额，`F(x)` 为从 `x` 开始的窗口和。右移一格的增量是 `F(x+1) - F(x) = v(x+k) - v(x)`。最优值为正时，最优窗口必与至少一个有钱的位置相交，因而存在最靠左的最优起点 `x`。前一次右移严格增益，后一次右移的增益至多为零。两个增量相减得到 `v(x) - v(x-1) + v(x+k-1) - v(x+k) > 0`。至少一项为正。前一项为正时，`x` 是某段起点。后一项为正时，`x+k-1` 是某段的闭区间终点。因此枚举每段的 `start` 和 `end_exclusive - k` 就够了。最优值为零时，初始值 `best=0` 已经正确。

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

第一例的最优窗口是 `[3, 8)`，其中位置 5 是空袋。最后一例的起点 3 落在首段内部，用来检查只试各区间起点会漏解。排序和二分共耗时 `O(n log n)`，空间 `O(n)`。用原始金额比较所有窗口后再取模。取模自测中 `1,001,000,000` 大于 `1,000,000,000`，前者的余数反而更小。窗口总额上限是 `10¹⁵`，在 C++ 或 Java 中用 64 位整数做乘法与累加。

上一题见 [02 · AI 助手辅助的仓库修复](02-ai-assistant-repo-bug-fix.md)。
