# Google Interview Prep · 14 Multi-Source BFS for Nearest Taxis and Signal Propagation

[Related practice and self-checks](../study/01-algorithms.md#graph-traversal-and-dependencies)

**Coding exercise · MLE / SWE · Medium**. The most recent source report is dated 2026-09-08. The exercise uses a rectangular grid. The main problem asks for the distance from each cell to its nearest source. The follow-up asks how long a signal takes to reach every target.

Moving one cell takes one unit of time, and you can move up, down, left, or right. **Enqueue every source at distance 0**, then run BFS once. BFS processes cells in order of increasing distance, so a cell's first enqueue already gives its distance from the nearest source. 01 Matrix and the nearest-taxi problem return the distance for each cell. Rotting Oranges and the signal propagation problem take the maximum distance among the targets. Return `-1` if any target is unreachable and 0 if there are no targets. [LC 542 · 01 Matrix](https://leetcode.com/problems/01-matrix/) · [LC 994 · Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)

## Python implementation

Use `S` for a source, `B` for a blocker, `T` for a target, and `.` for an open cell. For the integer grid in Rotting Oranges, map `2 → S`, `1 → T`, and `0 → B`.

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

One BFS takes `O(RC)` time and space. If you can remove at most one blocker, test the unchanged grid and then test each candidate blocker in turn. Compare the feasible results. With `B` blockers, this takes `O((B+1)RC)` time and `O(RC)` space. In `TBSBT`, either target is reachable by removing the blocker on its side. Both targets must share a single blocker removal, so there is no feasible solution.

**How to verify blocker removal.** Start with `SBT`. After opening the middle cell, the path from the source to the target still traverses two edges, so the result is 2. Then try a grid with an existing direct path and a blocker on a side route to check that “at most one” includes leaving all blockers in place.

**Follow-up on moving sources.** If you only add sources, propagate decreases in distance outward from the new sources. When a source moves away, distances in the area it used to cover may increase. Rerun BFS when you need exact values. If the results can lag behind updates, recompute periodically. The update interval bounds the age of the data. Any bound on distance error must be defined separately.

See the previous exercise, [13 · Constant-Time Range Duplicate Queries](13-range-duplicate-check.md).
