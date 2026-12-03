# Google Interview Prep · 03 Number of Islands

[Related practice and self-checks](../study/01-algorithms.md#graph-traversal-and-dependencies)

**SWE / MLE · Medium**. The interview reports list the frequency as Medium. The latest recorded appearance was 2026-09-30, and the problem appeared in phone interviews and onsite coding rounds.

**Practice problem**　Given a rectangular binary grid, return the number of four-connected groups of land cells while preserving the input grid. For the follow-up, start with a map entirely covered by water, add one land cell at a time, and report the current number of islands after each addition.

## Core Problem · Count the Islands

Scan the grid. Each time you find an unvisited land cell, increment the island count and mark the entire island using BFS or iterative DFS. Four-connectivity uses the neighbors above, below, to the left, and to the right. In BFS, mark each cell when you enqueue it to avoid adding it to the queue twice. Running time is `O(mn)` and worst-case extra space is `O(mn)`. The two `2×2` land blocks in the example touch only at a corner, so they form **2 islands**. [LC 200](https://leetcode.com/problems/number-of-islands/)

## Common Follow-up · Report the Island Count After Each Addition

Use a disjoint-set union structure. When a new land cell appears, increment the count by one, then union the cell with any existing land among its four neighbors. **Decrement the count by one each time you successfully merge two distinct roots.** For a duplicate addition, return the current count. With path compression and union by size, each addition takes amortized `O(α(k))` time, where `k` is the number of land cells already added. Storing the added coordinates in a dictionary takes `O(k)` space. [Dynamic version](https://leetcode.com/problems/number-of-islands-ii/)

| Order of additions | Island count after each step |
| --- | --- |
| `[(0,0),(0,1),(1,1)]` | `[1,1,1]`. The last cell joins the existing island. |
| `[(0,0),(0,2),(0,1),(0,1)]` | `[1,2,1,1]`. The third cell connects two islands, and the fourth addition is a duplicate. |

## Python Implementation

The static BFS stores visited land coordinates in `seen`. The dynamic version stores only the coordinates already added and raises `IndexError` for out-of-bounds additions.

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

**15-minute self-check**　Write the static BFS first, then write the dynamic disjoint-set solution. Test a grid with only water, diagonally adjacent land, duplicate additions, and a new cell whose two neighbors already belong to the same island. Confirm whether to use four-connectivity or eight-connectivity before coding.

[Previous problem · 01 Interval Scheduling and Resource Allocation](01-interval-scheduling.md)
