# Google 面试备考 · 12 用 runTest 找出所有坏对

[同类练习与自测](../study/01-algorithms.md#有约束的搜索和分组)

**编程练习 · RS / PhD Intern · Hard**。材料标为单次报告，日期为 2025-11-27。

把每个测试项当作节点，每个坏对当作一条无向边。`runTest(S)` 返回 `True` 当且仅当 `S` 内没有边。目标是找出**全部**坏对，尽量省查询次数。若坏对是 `(1,2)` 和 `(1,3)`，找到前者后就删除 1 和 2，会漏掉后者。[同类隐藏图查询模型 · Angluin 和 Chen](https://doi.org/10.1016/J.JCSS.2007.06.006)

## 先找内部无坏对的组，再查组间

1. **分组。** 当前组记作 `group`。先试着把剩余所有元素一起加入。若测试失败，二分找能安全加入的最长前缀，把前缀加入当前组，将紧接着的第一个冲突项留到下一组，然后继续处理后面的元素。只要固定当前组，前缀越长，失败就不会变回成功。这里把冲突项留待分组，它的边之后都要查。
2. **找边。** 对任意两组 `A, B`，测试 `A ∪ B`。两组内部都无坏对，所以失败一定是某条跨组边。失败时把较大的一侧平分，两半各自和另一侧继续测试。成功时跳过整块。两侧都只剩一个元素时，失败就确定了一条坏边。

## Python 实现

```python
from itertools import combinations


def find_bad_pairs(items, run_test):
    """items 是互不相同的可哈希 ID，返回坏对列表，端点顺序任意。"""
    remaining = list(items)
    groups = []

    while remaining:
        group = set()
        rejected = []
        start = 0
        while start < len(remaining):
            if run_test(group.union(remaining[start:])):
                group.update(remaining[start:])
                break

            # [start, lo) 可以加入，[start, hi) 不能加入。
            lo, hi = start, len(remaining)
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if run_test(group.union(remaining[start:mid])):
                    lo = mid
                else:
                    hi = mid

            group.update(remaining[start:lo])
            rejected.append(remaining[lo])
            start = lo + 1

        groups.append(list(group))
        remaining = rejected

    bad_pairs = []

    def search_cross(left, right):
        if run_test(set(left).union(right)):
            return
        if len(left) == len(right) == 1:
            bad_pairs.append((left[0], right[0]))
        elif len(left) >= len(right):
            mid = len(left) // 2
            search_cross(left[:mid], right)
            search_cross(left[mid:], right)
        else:
            mid = len(right) // 2
            search_cross(left, right[:mid])
            search_cross(left, right[mid:])

    for left, right in combinations(groups, 2):
        search_cross(left, right)

    return bad_pairs


hidden = {frozenset((1, 2)), frozenset((1, 3))}

def run_test(subset):
    return all(not (pair <= subset) for pair in hidden)

assert {frozenset(pair) for pair in find_bad_pairs(range(1, 5), run_test)} == hidden
assert find_bad_pairs(range(1, 5), lambda subset: True) == []
hidden = {frozenset((1, 2)), frozenset((2, 3)), frozenset((1, 3)), frozenset((4, 5))}
assert {frozenset(pair) for pair in find_bad_pairs(range(1, 7), run_test)} == hidden
```

**为什么查询次数是 `O(1 + K log N)`？** 设 `K` 是坏对总数。每次为下一组留下一个冲突项，都能把这次二分记在它与当前组之间的一条坏边上。当前组中的元素之后不会再参与分组，同一条边不会被记两次。后组的任何元素都曾被前组拒绝，所以任意两组之间至少有一条坏边，组对最多有 `K` 个。找边阶段每层只会继续拆仍含坏边的候选块，每条坏边最多经过 `O(log N)` 层。这个界只计算 oracle 调用，构造集合与执行 oracle 的实际耗时另计。

**怎么验答案？** 用三角形、两条不相连的边和孤立点组成小图，和逐对询问的结果做对照。逐对询问固定耗费 `N(N−1)/2` 次，坏边密集时也可以直接采用。按当前方法求全体坏边，只要 oracle 成功或失败的语义与题意一致，每个坏对都只落入一个组对的一条搜索路径。

上一题见 [11 · 单调步长子数组的元素和](11-sum-good-subarrays.md)。
