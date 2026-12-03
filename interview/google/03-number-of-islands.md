# Google 面试备考 · 03 岛屿数量

[同类练习与自测](../study/01-algorithms.md#图遍历和依赖)

**SWE / MLE · Medium**。材料记录频次为 Medium，最近一次为 2026-09-30，出现在电面和 onsite coding。

**练习题**　给定矩形二值网格，返回四连通陆地块数，保留输入网格。追问给一张初始全水的地图，逐次加陆地，每次返回当前岛屿数。

## 基础题 · 数岛

遍历网格。每遇到一块未访问的陆地，岛屿数加一，再用 BFS 或迭代 DFS 标记整座岛。四连通只看上下左右。BFS 在入队时标记，避免重复入队。时间 `O(mn)`，最坏额外空间 `O(mn)`。题面样例的两块 `2×2` 陆地只在角上相邻，因此是 **2 座岛**。[LC 200](https://leetcode.com/problems/number-of-islands/)

## 常见追问 · 每加一块陆地就报告岛屿数

用并查集。新增陆地先让计数加一，再与四邻中已有的陆地合并。**每成功合并两个不同的根，计数减一**。重复添加时直接返回当前计数。使用路径压缩和按大小合并，每次新增的摊还时间为 `O(α(k))`，其中 `k` 是已加入的陆地数。用字典存已加入的坐标时，空间为 `O(k)`。[动态版本](https://leetcode.com/problems/number-of-islands-ii/)

| 加地顺序 | 每步岛屿数 |
| --- | --- |
| `[(0,0),(0,1),(1,1)]` | `[1,1,1]`，最后一步接到已有岛 |
| `[(0,0),(0,2),(0,1),(0,1)]` | `[1,2,1,1]`，第三步连接两座岛，第四步重复 |

## Python 实现

静态 BFS 的 `seen` 记录已经标记的陆地坐标。动态版只存已经加入的坐标，越界的加地请求抛出 `IndexError`。

```python
from collections import deque


def neighbors(r, c):
    return ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))


def count_islands(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen = set()
    islands = 0
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == 0 or (r, c) in seen:
                continue
            islands += 1
            seen.add((r, c))
            queue = deque([(r, c)])
            while queue:
                for nr, nc in neighbors(*queue.popleft()):
                    if 0 <= nr < rows and 0 <= nc < cols:
                        if grid[nr][nc] == 1 and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            queue.append((nr, nc))
    return islands


def islands_after_adds(rows, cols, additions):
    parent, size = {}, {}

    def find(cell):
        while cell != parent[cell]:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    islands = 0
    for r, c in additions:
        if not (0 <= r < rows and 0 <= c < cols):
            raise IndexError("land coordinate out of bounds")
        cell = (r, c)
        if cell not in parent:
            parent[cell] = cell
            size[cell] = 1
            islands += 1
            for other in neighbors(r, c):
                if other not in parent:
                    continue
                a, b = find(cell), find(other)
                if a == b:
                    continue
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                islands -= 1
        yield islands


assert count_islands([]) == 0
assert count_islands([[1, 0], [0, 1]]) == 2
assert list(islands_after_adds(1, 3, [(0, 0), (0, 2), (0, 1), (0, 1)])) == [1, 2, 1, 1]
assert list(islands_after_adds(2, 2, [(0, 0), (0, 1), (1, 0), (1, 1)])) == [1, 1, 1, 1]
```

**15 分钟自测**　先写静态 BFS，再写动态并查集。测全水、对角相邻、重复添加，以及新增格的两个邻居已经属于同一座岛。开写前确认四连通还是八连通。

上一题见 [01 · 区间调度与资源分配](01-interval-scheduling.md)。
