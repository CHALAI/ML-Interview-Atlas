# Amazon 面试备考 · 11 GPU 文档分桶 DP

[同类练习与自测](../study/01-algorithms.md#有约束的搜索和分组)

**RS / MLE · Hard · 电面**。材料为 2026-04-28 的单次记录。把 `K` 个文档按长度升序排序，分为恰好 `G` 个非空连续桶。桶有几篇文档，就按该桶的最大长度补齐几篇。每个文档原长之和固定，所以最小化补齐后的总长度，也就最小化了 padding。非空输入需要 `1 ≤ G ≤ K`，练习允许空输入配零个桶。

## 从两个桶推到 G 个桶

排序后的长度记作 `L`，桶用半开区间 `[j, i)` 表示，成本为 `(i-j) * L[i-1]`。先想 `G=2`，只需枚举第一桶结束的位置。桶数增加时，固定最后一桶的起点 `j`，前缀 `[0, j)` 只需取已有的最优划分。

设 `dp[g][i]` 是把前 `i` 篇分成 `g` 桶的最小成本。`dp[0][0]=0`，其他 `dp[0][i]` 不可达。转移为 `dp[g][i] = min(dp[g-1][j] + (i-j) * L[i-1])`，其中 `g-1 ≤ j < i`。左侧至少留一篇给每个旧桶，最后一桶也有至少一篇。记录最优的 `j`，从 `(G, K)` 往回走就能重建切分。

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

输入为正整数长度，所以任意可行方案的成本至多为 `K * max(L)`，上面的哨兵值始终大于可行成本。排序耗时 `O(K log K)`，DP 耗时 `O(GK²)`，回溯和输出用 `O(K)`。保留切点需要 `O(GK)` 空间，只求成本时可把 DP 滚动到 `O(K)` 空间。样例的最优成本是 19，实际 padding 为 `19 - (1 + 3 + 4 + 7) = 4`。

如果题目要求返回原文档 ID，先对 `(长度, 原下标)` 排序，再用相同切点切下标数组。上面的代码在成本并列时保留最靠左的最后一刀，等长文档也都恰好出现一次。

## 追问 · 转移还能更快吗？

- **分治优化 `O(GK log K)`。** 记段成本为 `C(j,i)`。对 `a ≤ b < c ≤ d`，`C(a,c)+C(b,d)-C(a,d)-C(b,c) = (b-a)*(L[c-1]-L[d-1]) ≤ 0`。这是 Monge 条件。在每层取并列最优中的最左切点，其位置随右端点非递减，分治时可缩小候选范围。 [UNSW · 分治 DP 优化](https://www.cse.unsw.edu.au/~cs4128/21t3/lectures/10-dp2.pdf#page=67)
- **单调凸包优化 `O(GK)`。** 设查询值 `x=L[i-1]`，把候选写成直线 `y_j(x)=dp[g-1][j]-j*x`，查询最小值后加 `i*x`。从左到右扫描时，先将新合法且可达的 `j=i-1` 加入凸包。直线斜率 `-j` 严格递减，查询点 `x` 非递减，可用双端队列维护下凸包，每条直线至多入队、出队各一次。两个优化的复杂度都另计排序。 [UNSW · Convex Hull Trick](https://www.cse.unsw.edu.au/~cs4128/21t3/lectures/10-dp2.pdf#page=6)

同类练习里，LC 1959 保留原时间顺序，固定末段时要维护段内最大值。LC 410 比较的是最大单段和，可以用单调可行性二分。 [LC 1959](https://leetcode.com/problems/minimum-total-space-wasted-with-k-resizing-operations/) · [LC 410](https://leetcode.com/problems/split-array-largest-sum/)

上一题见 [10 · 组织树薪资汇总](10-org-chart-salary-aggregation.md)。
