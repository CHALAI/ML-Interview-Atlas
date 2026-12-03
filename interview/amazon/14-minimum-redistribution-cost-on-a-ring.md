# Amazon 面试备考 · 14 环形仓库调货的最小成本

[同类练习与自测](../study/01-algorithms.md#滑动窗口连续段与环)

**SWE / MLE · Medium · OA**。材料为 2026-06-09 的一则记录。给定至少一个仓库及各自的非负整数库存，每把一件货移过一条相邻边就花费 1。先选整个过程统一的方向，再以最低成本让各仓库达到平均库存。题面保证总库存可被仓库数整除。

## 守恒决定每条边的流量

设平均库存为 `avg`，仓库 `i` 的盈余为 `d[i] = products[i] - avg`。记 `P[i] = d[0] + … + d[i]`，最后一个前缀和等于 0。直线上，切断任意相邻边后，左侧有多少净盈余，就必须经这条边净移走多少货。若允许任一方向，最少移动次数为前 `n-1` 个 `abs(P[i])` 之和。

环上多了一条边。按顺时针编号，记 `F[i]` 为从 `i` 运到 `i+1` 的件数，下标按 `n` 取模。仓库 `i` 的流出减流入必须等于 `d[i]`，所以 `F[i] - F[i-1] = d[i]`，也就是 `F[i] = c + P[i]`。所有流量都要非负，最小可行的 `c` 是 `-min(P)`。再增大 `c` 会让所有边的成本一起增加。

- **顺时针。** 各边流量为 `P[i] - min(P)`，总成本为 `sum(P) - n * min(P)`。
- **逆时针。** 在同一组边上反向运输，守恒式的盈余符号随之反转。各边流量为 `max(P) - P[i]`，总成本为 `n * max(P) - sum(P)`。

两个方向各自的最优流量都至少有一条零流量边。沿该边把环切开，从运输方向的起点依次处理仓库。每站收完上游的货后，留下 `avg` 件，再把需要转出的货送走，就能执行算出的流量。

## 一次扫描前缀和

只维护前缀和的总和、最小值和最大值。三者都可从 0 起步，因为最后一个前缀和为 0。两种方向各包含 `n` 条边。

```python
def minimum_redistribution_cost(products: list[int]) -> int:
    n = len(products)
    if n == 0 or any(count < 0 for count in products):
        raise ValueError("expected a nonempty list of nonnegative counts")
    avg, remainder = divmod(sum(products), n)
    if remainder:
        raise ValueError("the total must be divisible by the warehouse count")

    prefix = total = low = high = 0
    for count in products:
        prefix += count - avg
        total += prefix
        low = min(low, prefix)
        high = max(high, prefix)

    clockwise = total - n * low
    anticlockwise = n * high - total
    return min(clockwise, anticlockwise)


assert minimum_redistribution_cost([1, 11, 1, 1, 1]) == 20
assert minimum_redistribution_cost([0, 2, 1]) == 1
assert minimum_redistribution_cost([3, 3, 3]) == 0
assert minimum_redistribution_cost([42]) == 0
assert minimum_redistribution_cost([0, 2, 2, 0]) == 4
```

第一例的前缀和为 `[-2, 6, 4, 2, 0]`，两个方向都花 20。第二例为 `[-1, 0, 0]`，顺时针费用 2，逆时针费用 1。时间 `O(n)`，额外空间 `O(1)`。

**追问 · 可以混合运输方向。** 若允许每条边独立选方向，守恒仍给出有符号的净流量 `F[i] = c + P[i]`，费用变为 `Σ|c + P[i]|`，取 `c = -median(P)` 即达最小。对 `[0, 2, 2, 0]`，两间有盈余的仓库分别往相反方向运一件，费用为 2。加回全程统一方向的约束后，最优费用为 4。

上一题见 [13 · 手写 PyTorch InfoNCE](13-handwritten-infonce-pytorch.md)。
