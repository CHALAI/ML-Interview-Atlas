# Google 面试备考 · 13 常数时间查询区间内是否有重复

[同类练习与自测](../study/01-algorithms.md#滑动窗口连续段与环)

**编程练习 · MLE/SWE · Medium**。材料报告日期为 2026-09-29。练习版将查询多、更新少作为设计前提。

给定整数数组，反复询问下标从 0 开始的闭区间 `[l, r]` 内是否所有元素都不同。直接做法是从 `l` 扫到 `r`，用集合记录见过的值，遇到重复就提前返回。最坏要扫描整个区间，时间和额外空间都是 `O(r - l + 1)`。

## 预处理每个右端点的最左边界

用滑动窗口维护以 `r` 结尾的最长无重复区间，记它的左端点为 `left[r]`。加入 `a[r]` 时，沿用上一个窗口的左边界。如果 `a[r]` 上次出现的位置 `prev` 仍在窗口里，就把左边界移动到 `prev + 1`。从未出现时令 `prev = -1`。因此 `left[r] = max(left[r - 1], prev + 1)`，初始边界为 0。一趟扫描用字典记录每个值的最后出现位置，先查询旧位置，再写入 `r`。

查询 `[l, r]` 时只读 `left[r]`。从该边界往右截取的区间都没有重复，向左扩到边界之外就会包含重复值，因此判断 `l >= left[r]` 即可。例如 `[1, 2, 2, 1]` 的 `left` 为 `[0, 0, 2, 2]`。扫描最后一个 `1` 时，它上次在下标 0，左边界仍为 2，否则窗口会重新包含两个 `2`。

## Python 实现

`is_unique(l, r)` 返回区间内是否全部不同，要求 `0 <= l <= r < n`。`update(index, value)` 要求 `0 <= index < n`。无效下标或空区间均抛出 `IndexError`。构造时复制输入，后续修改原列表不会影响查询。

```python
class RangeDuplicateCheck:
    def __init__(self, values: list[int]):
        self._values = values.copy()
        self._left = self._build_left()

    def _build_left(self) -> list[int]:
        last_seen: dict[int, int] = {}
        left = []
        start = 0
        for r, value in enumerate(self._values):
            start = max(start, last_seen.get(value, -1) + 1)
            left.append(start)
            last_seen[value] = r
        return left

    def is_unique(self, l: int, r: int) -> bool:
        if not 0 <= l <= r < len(self._values):
            raise IndexError("invalid inclusive range")
        return l >= self._left[r]

    def update(self, index: int, value: int) -> None:
        if not 0 <= index < len(self._values):
            raise IndexError("index out of range")
        self._values[index] = value
        self._left = self._build_left()


values = [1, 2, 2, 1]
check = RangeDuplicateCheck(values)
assert check.is_unique(2, 3)
assert not check.is_unique(1, 3)
assert check.is_unique(1, 1)
values[2] = 3
assert not check.is_unique(0, 2)
check.update(2, 3)
assert check.is_unique(0, 2)
assert not check.is_unique(0, 3)

check = RangeDuplicateCheck([1, 2, 3, 4])
assert check.is_unique(0, 3)
check.update(1, 1)
assert not check.is_unique(0, 3)  # 更新前部可能影响远处的右端点。
assert check.is_unique(1, 3)
```

预处理时间 `O(n)`（按哈希表操作的平均成本），空间 `O(n)`，每次查询 `O(1)`。改掉一个值后，该位置以及旧值、新值各自的下一次出现位置，其 `prev` 可能变化。变化能通过前缀最大值影响后续许多 `left`，所以每次更新直接重建，时间 `O(n)`，空间 `O(n)`。

**验证方法**　每次更新后任选一个右端点，把左端点从该位置向 0 移动。查询结果应从 `True` 至多变为一次 `False`，分界可以用 `len(set(values[l:r+1])) == r-l+1` 的直接实现核对。

上一题见 [12 · 用 runTest 找出所有坏对](12-find-all-bad-pairs.md)。
