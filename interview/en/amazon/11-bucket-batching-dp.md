# Amazon Interview Prep · 11 Dynamic Programming for GPU Document Batching

[Related practice and self-checks](../study/01-algorithms.md#constrained-search-and-partitioning)

**RS / MLE · Hard · Phone screen.** Based on a single interview report dated 2026-04-28. Sort `K` documents by length and split them into exactly `G` nonempty contiguous batches. Pad every document in a batch to that batch's maximum length. The sum of the original document lengths is fixed, so minimizing the total padded length also minimizes the amount of padding. A nonempty input requires `1 ≤ G ≤ K`, and the exercise allows empty input with zero batches.

## From Two Batches to G Batches

Let `L` be the sorted lengths. A batch is a half-open interval `[j, i)` with cost `(i-j) * L[i-1]`. Start with `G=2` and try every possible endpoint of the first batch. With more batches, fix the start `j` of the final batch and use the best partition already computed for the prefix `[0, j)`.

Let `dp[g][i]` be the minimum cost of splitting the first `i` documents into `g` batches. Set `dp[0][0]=0` and leave the other `dp[0][i]` states unreachable. The recurrence is `dp[g][i] = min(dp[g-1][j] + (i-j) * L[i-1])` over `g-1 ≤ j < i`. The prefix must leave at least one document for each earlier batch, and the final batch must contain at least one. Store the best `j` and trace back from `(G, K)` to reconstruct the partition.

```python
def min_padded_batches(lengths: list[int], groups: int) -> tuple[int, list[list[int]]]:
    n = len(lengths)
    if n == 0 and groups == 0:
        return 0, []
    if not 1 <= groups <= n:
        raise ValueError("each batch must be nonempty")
    if any(length <= 0 for length in lengths):
        raise ValueError("document lengths must be positive")

    ordered = sorted(lengths)
    unreachable = n * ordered[-1] + 1
    dp = [[unreachable] * (n + 1) for _ in range(groups + 1)]
    parent = [[-1] * (n + 1) for _ in range(groups + 1)]
    dp[0][0] = 0

    for g in range(1, groups + 1):
        for end in range(g, n + 1):
            longest = ordered[end - 1]
            for start in range(g - 1, end):
                cost = dp[g - 1][start] + (end - start) * longest
                if cost < dp[g][end]:
                    dp[g][end] = cost
                    parent[g][end] = start

    batches = []
    end = n
    for g in range(groups, 0, -1):
        start = parent[g][end]
        batches.append(ordered[start:end])
        end = start
    batches.reverse()
    return dp[groups][n], batches


assert min_padded_batches([7, 3, 1, 4], 2) == (19, [[1, 3, 4], [7]])
assert min_padded_batches([1, 3, 4, 7], 1) == (28, [[1, 3, 4, 7]])
assert min_padded_batches([4, 1, 4], 3) == (9, [[1], [4], [4]])
assert min_padded_batches([], 0) == (0, [])
assert min_padded_batches([2, 2, 2], 2) == (6, [[2], [2, 2]])
```

The lengths are positive integers, so every feasible partition costs at most `K * max(L)`. The sentinel in the code always exceeds that bound. Sorting takes `O(K log K)`, the DP takes `O(GK²)`, and backtracking and producing the output take `O(K)`. Storing the cuts takes `O(GK)` space. If you only need the cost, roll the DP rows to use `O(K)` space. The optimal cost for the example is 19, and its padding is `19 - (1 + 3 + 4 + 7) = 4`.

If the task asks for the original document IDs, sort `(length, original index)` pairs and apply the same cuts to the index array. When costs tie, the code keeps the leftmost final cut, and each document of a duplicate length still appears exactly once.

## Follow-up · Can the Transition Run Faster?

- **Divide-and-conquer optimization in `O(GK log K)`.** Let `C(j,i)` be the cost of a segment. For `a ≤ b < c ≤ d`, `C(a,c)+C(b,d)-C(a,d)-C(b,c) = (b-a)*(L[c-1]-L[d-1]) ≤ 0`. This is the Monge condition. For each DP layer, choosing the leftmost optimal cut makes the cut position nondecreasing as the right endpoint increases. Divide and conquer can use that property to narrow the candidate range. [UNSW · Divide-and-Conquer DP Optimization](https://www.cse.unsw.edu.au/~cs4128/21t3/lectures/10-dp2.pdf#page=67)
- **Monotone convex hull optimization in `O(GK)`.** Use `x=L[i-1]` as the query value and write each candidate as a line `y_j(x)=dp[g-1][j]-j*x`. Find the minimum and add `i*x`. As you scan from left to right, first add the newly legal, reachable index `j=i-1` to the hull. The slopes `-j` strictly decrease and the query points `x` are nondecreasing. Maintain the lower hull in a deque, where each line is inserted and removed at most once. The running times for both optimizations exclude sorting. [UNSW · Convex Hull Trick](https://www.cse.unsw.edu.au/~cs4128/21t3/lectures/10-dp2.pdf#page=6)

In the related problem LC 1959, the original time order is preserved, so track the maximum within the final segment as you consider its start. LC 410 compares the largest sum of any single segment, allowing a binary search with a monotone feasibility check. [LC 1959](https://leetcode.com/problems/minimum-total-space-wasted-with-k-resizing-operations/) · [LC 410](https://leetcode.com/problems/split-array-largest-sum/)

See the previous question, [10 · Org Chart Salary Aggregation](10-org-chart-salary-aggregation.md).
