# TikTok 面试备考 · 04 递减收益鱼塘的最大渔获

[同类练习与自测](../study/01-algorithms.md#top-k选择和贪心)

**RS · Medium**。材料标为单次报告，日期为 2026-10-09，轮次为技术筛选。

第 `i` 个鱼塘当前每小时能捕 `M[i]` 条鱼。每捕鱼一小时，只有被选鱼塘的下一小时收益减 1。给定总时长 `K`，返回最大渔获的精确整数。先确认收益是否可以为负。下面约定 `M[i]` 和 `K` 为非负整数，收益最低为 0，全部耗尽后的剩余小时收益为 0。[LC 1648 · Sell Diminishing-Valued Colored Balls](https://leetcode.com/problems/sell-diminishing-valued-colored-balls/)

## 从逐小时贪心到分层求和

初始收益为 `m` 的鱼塘提供数列 `m, m−1, …, 1`，选某个收益前要先选完它之前的那些项。每个鱼塘尚未选的最大值都在数列头部，因此取当前最大头部，既取到了全局剩余的最大值，也满足每个鱼塘的前缀约束。最大堆可以直接模拟这一过程。

将初始收益降序排序。若已有 `c` 个鱼塘的当前收益同为 `high`，下一个尚未并入的收益为 `low`，这 `c` 个塘会先贡献从 `high` 到 `low+1` 的各一轮。共有 `c × (high−low)` 次选择。若时间不足，就用 `divmod(K, c)` 得到完整轮数 `q` 和余下次数 `r`。完整轮覆盖 `high` 到 `high−q+1`，余下 `r` 次各捕 `high−q` 条。相邻收益相同则本层耗时为 0，后续一起处理。

`M=[90,100], K=100` 时，先捕 `100` 到 `91`，共 `955` 条。剩余 90 小时由两个鱼塘轮流贡献 `90` 到 `46`，共 `6,120` 条。总计 **7,075**。

## Python 实现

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
assert max_fish([4, 4, 2], 3) == 11   # 一整轮再取同层的一个塘
assert max_fish([2, 1], 20) == 4      # 耗尽后剩余小时收益为零
assert max_fish([0, 0], 5) == 0
assert max_fish([7], 0) == 0
assert max_fish([], 10) == 0
for amounts in ([1, 3, 7], [4, 4, 4], [9, 0, 4, 1]):
    for hours in range(sum(amounts) + 2):
        assert max_fish(amounts, hours) == max_fish_heap(amounts, hours)
```

设 `L = min(K, sum(M))`。堆需要 `O(N + L log(N+1))` 时间。排序后至多扫 `N` 层，每层常数次算术运算，总时间 `O(N log N)`，与 `K` 无关。两种实现都用 `O(N)` 额外空间。

**阈值追问。** 收益至少为 `t ≥ 1` 的可选项有 `Σ max(M[i]−t+1, 0)` 个，随 `t` 单调减少。令 `L > 0`，可二分找到第 `L` 大收益所在阈值 `t`。先取所有严格大于 `t` 的项并按等差数列求和，再用收益为 `t` 的项补足。这样无需排序，时间为 `O(N log(1+max(M)))`。

上一题见 [03 · 数组中的第 K 大元素](03-kth-largest-quickselect.md)。
