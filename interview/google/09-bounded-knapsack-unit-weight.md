# Google 面试备考 · 09 单位重量的有界背包

**SWE · Medium**。材料标为单次报告，日期为 2026-10-16，轮次为技术筛选。

每种物品给出 `(价值, 库存)`，每件恰好重 1。容量为 `W`，可以少装，求最大总价值。例：`[(9,2), (6,3), (2,20)]`，`W=4`，取两件价值 9 和两件价值 6，得到 **30**。

## 先写排序贪心

按价值降序，每种最多取 `min(库存, 剩余容量)` 件。所有物品重量相同，如果某个方案选了低价值物品，同时还有一件更高价值的物品没选，两者交换不会增加重量，且总价值更高。容量只是上限，所以价值为 0 或负数的物品可以跳过。

```python
def max_value(items: list[tuple[int, int]], capacity: int) -> int:
    total = 0
    for value, stock in sorted(items, key=lambda item: item[0], reverse=True):
        if capacity == 0 or value <= 0:
            break
        count = min(stock, capacity)
        total += value * count
        capacity -= count
    return total


assert max_value([(9, 2), (6, 3), (2, 20)], 4) == 30
assert max_value([(5, 2), (-1, 100)], 10) == 10
```

## 追问 · 用库存总数做 Quickselect

随机选一个价值，按高于、等于、低于它划分物品类型。比较容量和高价值组的**总库存**。如果高价值组已经能填满容量，只在那组继续找。如果能整组拿下，就把它的总价值计入，接着装等值组。还有位置才去低价值组。相同价值集中处理，库存再大也无需展开成单件。

```python
from random import choice


def max_value_quickselect(items: list[tuple[int, int]], capacity: int) -> int:
    candidates = [(value, stock) for value, stock in items if value > 0 and stock > 0]
    total = 0

    while capacity and candidates:
        pivot, _ = choice(candidates)
        higher, lower = [], []
        higher_count = higher_value = equal_count = 0

        for value, stock in candidates:
            if value > pivot:
                higher.append((value, stock))
                higher_count += stock
                higher_value += value * stock
            elif value < pivot:
                lower.append((value, stock))
            else:
                equal_count += stock

        if capacity < higher_count:
            candidates = higher
            continue

        total += higher_value
        capacity -= higher_count
        count = min(capacity, equal_count)
        total += count * pivot
        capacity -= count
        candidates = lower

    return total


assert max_value_quickselect([(9, 2), (6, 3), (2, 20)], 4) == 30
assert max_value_quickselect([(8, 1), (8, 3), (7, 1)], 3) == 24
assert max_value_quickselect([(4, 10**9)], 10**8) == 4 * 10**8
```

设有 `n` 种物品。排序法耗时 `O(n log n)`。随机 Quickselect 每轮只保留一个分区，期望 `O(n))、最坏 `O(n²)`，这里用辅助列表，空间 `O(n)`。背包 DP 可以用滑动最大值将各类转移做到 `O(nW)`，直接枚举每类取多少件还要乘上枚举次数。面试先讲交换证明，再写更直接的排序法。

上一题见 [08 · 共享同一数字的最大组](08-oa-largest-group-sharing-a-digit.md)。
