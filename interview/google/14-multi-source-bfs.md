# Google 面试备考 · 14 多源 BFS：最近出租车与信号传播

[同类练习与自测](../study/01-algorithms.md#图遍历和依赖)

**编程练习 · MLE / SWE · Medium**。材料最近一次报告为 2026-09-08。练习用矩形网格，主问题是找每格到最近源点的距离，追问改为让信号覆盖所有目标。

网格里每走一格耗时 1，允许上下左右移动。把**所有源点同时以距离 0 入队**，再做一次 BFS。BFS 按距离递增处理，同一个格子第一次入队时，就已经找到了离它最近的源点。01 Matrix 与最近出租车返回每格距离。烂橘子与信号传播取所有目标的最大距离，若有目标不可达则返回 `-1`，没有目标则返回 0。[LC 542 · 01 Matrix](https://leetcode.com/problems/01-matrix/) · [LC 994 · Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)

## Python 实现

用 `S` 表示源、`B` 表示障碍、`T` 表示目标，`.` 可通行。整数橘子题可对应为 `2 → S`、`1 → T`、`0 → B`。

```python
from collections import deque


def source_distances(grid, opened_blocker=None):
    if not grid:
        return []

    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == "S":
                dist[r][c] = 0
                queue.append((r, c))

    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if not (0 <= nr < rows and 0 <= nc < cols) or dist[nr][nc] != -1:
                continue
            if grid[nr][nc] == "B" and (nr, nc) != opened_blocker:
                continue
            dist[nr][nc] = dist[r][c] + 1
            queue.append((nr, nc))
    return dist


def signal_time(grid, opened_blocker=None):
    dist = source_distances(grid, opened_blocker)
    latest = 0
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == "T":
                if dist[r][c] == -1:
                    return -1
                latest = max(latest, dist[r][c])
    return latest


def best_signal_time(grid):
    best = signal_time(grid)
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == "B":
                time = signal_time(grid, opened_blocker=(r, c))
                if time >= 0 and (best == -1 or time < best):
                    best = time
    return best


assert source_distances(["S..S"]) == [[0, 1, 1, 0]]
assert signal_time(["STT", "TTB", "BTT"]) == 4
assert signal_time(["..T"]) == -1
assert signal_time(["S.."]) == 0
assert best_signal_time(["SBT"]) == 2
assert best_signal_time(["TBSBT"]) == -1
```

单次 BFS 的时间和空间均为 `O(RC)`。允许拆最多一个障碍时，分别测试不拆和拆掉每个候选，比较可行结果。若有 `B` 个障碍，时间 `O((B+1)RC)`、空间 `O(RC)`。在 `TBSBT` 中，每个目标各自拆一格都能到达，但全图只能共用一个拆除点，所以整体无解。

**拆障碍的验证方法**　先画 `SBT`，拆中间一格后，源到目标仍需走两条边，结果为 2。再用已有直达路径且障碍在旁路的图验证「最多一个」包含不拆的方案。

**移动源追问**　只新增源点时，可以从这些点继续传播距离的下降。源点移走时，原来由它覆盖的距离可能变大。需要精确值时可重新做 BFS，允许结果有时间延迟时可以定期重算。更新间隔限制的是数据有多旧，距离误差需要另外定义。

上一题见 [13 · 常数时间查询区间内是否有重复](13-range-duplicate-check.md)。
