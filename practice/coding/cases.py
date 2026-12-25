"""Public, reproducible checks. No answers are obtained from reference.py.

公开、可复现的测试用例。所有预期结果独立于参考实现。
"""

from math import log
from typing import NamedTuple


class Case(NamedTuple):
    args: tuple
    expected: object
    en: str
    zh: str


class Task(NamedTuple):
    title: tuple[str, str]
    hint: tuple[str, str]
    cases: list[Case]


def _all_cuts(lengths, capacity, launch):
    """For tiny queues, try every set of cuts independently of the DP solution."""
    n = len(lengths)
    options = []
    for mask in range(1 << (n - 1)):
        ends = [i + 1 for i in range(n - 1) if mask & (1 << i)] + [n]
        groups = [lengths[a:b] for a, b in zip([0] + ends, ends)]
        work = [len(group) * max(group) for group in groups]
        if max(work) <= capacity:
            options.append((sum(work) + len(work) * launch, len(work), ends))
    cost, _, cuts = min(options)
    return cost, cuts


TASKS = {
    "window": Task(
        ("Distinct visitors", "活跃用户去重"),
        ("When an event expires, the user might have a more recent event.",
         "旧事件过期时，先想想同一用户有没有更新的记录。"),
        [
            Case(([(0, "a"), (2, "b"), (3, "a"), (5, "a"), (5, "c")], 3), [1, 2, 2, 1, 2],
                 "Exclude the left boundary and count each prefix.", "左边界不计入。每收到一条就输出一次。"),
            Case(([], 5), [], "No events, no observations.", "没有事件就没有输出。"),
            Case(([(1, "u"), (2, "u"), (4, "v")], 3), [1, 1, 2],
                 "One recent event keeps u active.", "u 还有一条未过期的事件。"),
            Case(([(3, "u"), (3, "v"), (3, "u")], 1), [1, 2, 2],
                 "Equal times still arrive in order.", "同一时刻也有输入先后顺序。"),
            Case(([(-9, "a"), (-9, "a"), (-8, "b"), (30, "z")], 2), [1, 1, 2, 1],
                 "A gap can expire several events.", "一次长间隔可能让多条事件同时过期。"),
            Case(([(3, "b"), (2, "a")], 2), ValueError,
                 "Reject a backwards timestamp.", "拒绝时间倒退的输入。"),
            Case(([], 0), ValueError, "Validate even before the first event.", "空输入也要检查窗口大小。"),
            Case(([(1, "a")], -1), ValueError, "Span must be positive.", "窗口长度必须为正。"),
        ],
    ),
    "waves": Task(
        ("Parallel refresh rounds", "并行刷新轮次"),
        ("Freeze all ready jobs before updating their dependents.",
         "先固定这一轮可以启动的所有任务，再更新依赖它们的任务。"),
        [
            Case((["serve", "vocab", "docs", "index"], [("docs", "index"), ("vocab", "index"), ("index", "serve")]),
                 [["docs", "vocab"], ["index"], ["serve"]],
                 "Both parents must finish before indexing.", "建立索引前，两个前置任务都要完成。"),
            Case((["b", "a", "c"], [("b", "a"), ("b", "a")]), [["b", "c"], ["a"]],
                 "Include isolated jobs. Repeated edges count once.", "保留孤立任务，重复依赖只算一次。"),
            Case((["d", "c", "a", "b"], [("b", "c"), ("a", "d")]), [["a", "b"], ["c", "d"]],
                 "Sort the whole next round.", "对下一轮整体排序。"),
            Case(([], []), [], "Empty graph.", "空图。"),
            Case((["a", "b", "c"], [("b", "c"), ("c", "b")]), ValueError,
                 "A separate cycle can survive a valid first round.", "首轮有任务可执行，其他部分仍可能有环。"),
            Case((["x"], [("x", "x")]), ValueError, "Self-dependency is a cycle.", "自依赖也是环。"),
            Case((["x"], [("x", "y")]), ValueError, "Unknown consumer.", "下游任务不存在。"),
            Case((["x"], [("y", "x")]), ValueError, "Unknown prerequisite.", "前置任务不存在。"),
            Case((["x", "x"], []), ValueError, "Job names must be unique.", "任务名不能重复。"),
        ],
    ),
    "moments": Task(
        ("Merge shard statistics", "合并分片统计量"),
        ("Track the sum of squared deviations. How far does each shard mean move?",
         "跟踪离差平方和。合并后，每个分片的均值相对新均值偏移了多少？"),
        [
            Case(([(2, 1, 1), (1, 4, 0)],), (3, 2.0, 8 / 3),
                 "Imagine reconstructing the three values 0, 2 and 4.", "可以还原为三个样本 0、2、4。"),
            Case(([],), (0, 0.0, 0.0), "Return the empty summary.", "返回空样本的约定值。"),
            Case(([(0, 900, 2), (4, -1, 7), (0, -9, 1)],), (4, -1.0, 7.0),
                 "Zero-size shards have no weight.", "空分片的权重为零。"),
            Case(([(0, 10, 1)],), (0, 0.0, 0.0), "All shards can be empty.", "可能所有分片都为空。"),
            Case(([(1, 10, 0), (3, 10, 4)],), (4, 10.0, 3.0),
                 "Weight variances by population size.", "按分片样本量给方差加权。"),
            Case(([(2, 10**12, 1), (2, 10**12 + 4, 1)],), (4, 10**12 + 2.0, 5.0),
                 "Large offsets can erase variance in E[x²] − E[x]².", "大偏移下用平方均值减均值平方会损失精度。"),
            Case(([(2, -2, 0), (1, 1, 0), (1, 3, 0)],), (4, 0.0, 4.5),
                 "Different means contribute even with zero within-shard variance.", "组内方差为零时仍有组间差异。"),
            Case(([(-1, 2, 3)],), ValueError, "Reject negative counts.", "样本量不能为负。"),
            Case(([(0, 0, -1)],), ValueError, "Check variance even for an empty shard.", "空分片的方差也不能为负。"),
        ],
    ),
    "threshold": Task(
        ("Choose an alert threshold", "选择告警阈值"),
        ("At one cutoff, every sample tied on score changes together.",
         "跨过一个分数时，所有同分样本要一起改变预测。"),
        [
            Case(([(6, 1), (8, 0), (9, 1), (6, 0)], 1), (9, 1, 0),
                 "Both sixes would enter. Avoid an extra false alarm at eight.", "两个 6 分样本必须一起选。降到 8 分只会增加误报。"),
            Case(([(2, 1), (2, 0)], 0), (None, 0, 0),
                 "A cutoff cannot split a tie.", "阈值不能拆散同分样本。"),
            Case(([(2, 0), (2, 1), (3, 1), (2, 1)], 1), (2, 3, 1),
                 "Spending the entire budget is allowed.", "误报数可以刚好等于预算。"),
            Case(([(9, 0), (-1, 1), (7, 1)], 1), (-1, 2, 1),
                 "Scores need not be probabilities.", "分数可以是负数。"),
            Case(([(1, 0), (5, 0)], 9), (None, 0, 0), "No positives to recover.", "没有正样本。"),
            Case(([], 0), (None, 0, 0), "No candidate cutoff.", "没有候选阈值。"),
            Case(([(4, 0), (1, 2)], 0), ValueError,
                 "Validate labels even below an infeasible cutoff.", "即使超出预算，也要检查后面的标签。"),
            Case(([], -1), ValueError, "Nonnegative budget required.", "预算不能为负。"),
        ],
    ),
    "attention": Task(
        ("Attention with cached keys", "带缓存的注意力"),
        ("Query i sits at key position K − Q + i. Which scores may determine the maximum?",
         "第 i 个查询的绝对位置是 K − Q + i。哪些分数能参与最大值计算？"),
        [
            Case(([[0, 0, 0, 99], [0, 0, 0, 0]], [1, 4, 8, 12], [False, True, True, True]), [6.0, 8.0],
                 "The first new query sees keys 1 and 2.", "第一个新查询可见键 1 和 2。"),
            Case(([[0, 0], [0, 0]], [6, 4], [False, True]), [0.0, 4.0],
                 "A fully blocked row yields zero.", "整行都被遮挡时输出零。"),
            Case(([[0, log(3)]], [10, 2], [True, True]), [4.0],
                 "Weights are 1/4 and 3/4.", "两个权重分别是 1/4 和 3/4。"),
            Case(([[10000, 10000, 90000]], [7, -3, 100], [True, True, False]), [2.0],
                 "An excluded logit cannot set the scale.", "被遮挡的分数不能影响归一化。"),
            Case(([[-9999, -9999]], [1, -5], [True, True]), [-2.0],
                 "Avoid underflow on large negative scores.", "极小分数也要防止数值下溢。"),
            Case(([], [2], [True]), [], "A cache can receive an empty chunk.", "允许空的新查询块。"),
            Case(([[1], [2]], [1], [True]), ValueError, "Q cannot exceed K.", "Q 不能大于 K。"),
            Case(([[1, 2], [1]], [1, 2], [True, True]), ValueError, "Ragged scores.", "分数矩阵每行必须等长。"),
            Case(([[1]], [1], []), ValueError, "Mask length must match K.", "掩码长度应为 K。"),
        ],
    ),
    "fusion": Task(
        ("Merge ranked candidates", "合并多路候选"),
        ("Keep the original one-based rank. Reset the seen set for each source.",
         "使用原列表中从 1 开始的名次。每一路都要单独去重。"),
        [
            Case(([["yak", "yak", "bee"], ["bee", "fox"]], 2), ["bee", "yak"],
                 "Only the first yak contributes. Both sources vote for bee.", "yak 只算首次，bee 在两路都得分。"),
            Case(([["p", "p", "a"], ["q", "z"]], 4), ["p", "q", "z", "a"],
                 "The repeated ID still occupies rank two.", "重复项仍占第二名的位置。"),
            Case(([["z", "a"], ["b", "z", "c", "d", "e", "a"], ["a", "f", "g", "h", "i", "z"]], 2), ["a", "z"],
                 "Equal rational sums tie even if floats round differently.", "分数和相等时按 ID 排序，注意浮点舍入。"),
            Case(([[], ["星", "a"], ["a", "星"]], 8), ["a", "星"],
                 "Keep only distinct available candidates.", "结果不能包含重复候选。"),
            Case(([["x"], ["y"], ["z"], ["z"]], 1), ["z"],
                 "Fuse before applying the final limit.", "先合并所有来源，再截取前 k 项。"),
            Case(([["a"]], 0), [], "Zero slots.", "名额为零。"),
            Case(([], 3), [], "No sources.", "没有召回来源。"),
            Case(([], -1), ValueError, "Negative limit.", "名额不能为负。"),
        ],
    ),
    "asof": Task(
        ("Point-in-time features", "按请求时间还原特征"),
        ("Use the last write for each (key, time). Search backwards only to the latest eligible time.",
         "每个键在同一时刻保留最后一次写入。只查不晚于请求时间的最近一条记录。"),
        [
            Case(([("x", 5, 2), ("x", 0, 7), ("x", 5, 0)], [("x", 6), ("x", 9), ("x", 3), ("z", 4)], 4),
                 [0, None, 7, None], "Honor request order and the last write at time five.", "按请求顺序输出。时刻 5 以最后写入为准。"),
            Case(([("x", 2, 8)], [("x", 1), ("x", 2), ("x", 4), ("x", 5)], 3), [None, 8, 8, None],
                 "Age zero is visible. Age equal to ttl has expired.", "刚写入可见，存活时间恰好等于 ttl 时过期。"),
            Case(([("x", 1, 7), ("x", 2, None), ("x", 4, 1)], [("x", 2), ("x", 3), ("x", 4)], 8),
                 [None, None, 1], "A deletion blocks older values.", "删除后不能回退到更早的值。"),
            Case(([("x", -1, 8), ("y", 0, 7)], [("y", -1), ("x", 0), ("y", 0)], 2), [None, 8, 7],
                 "Do not mix keys.", "不同键的记录要分开。"),
            Case(([], [("a", 1)], 1), [None], "Missing feature.", "特征缺失。"),
            Case(([("a", 1, 3)], [], 4), [], "No requests.", "没有请求。"),
            Case(([], [], 0), ValueError, "Validate ttl even with no requests.", "空请求列表也要检查 ttl。"),
        ],
    ),
    "batches": Task(
        ("Plan padded work", "规划补齐批次"),
        ("Try all feasible first batches. Each choice leaves a shorter suffix to solve.",
         "枚举第一个批次的所有可行终点，剩余部分是更短的后缀问题。"),
        [
            Case(([4, 1, 1, 4], 8, 2), (16, [1, 3, 4]),
                 "Filling the first batch greedily can waste work.", "第一批尽量装满可能浪费计算量。"),
            Case(([2, 2, 2], 4, 1), (8, [1, 3]),
                 "Break equal-cost, equal-count ties by earliest differing end.", "代价和批次数都相同时，优先更小的首个不同端点。"),
            Case(([3, 3, 3], 9, 0), (9, [3]),
                 "Fewer launches win a cost tie.", "代价相等时，优先选择批次数少的方案。"),
            Case(([2, 4], 8, 10), (18, [2]), "Capacity ignores launch cost.", "容量限制只看补齐后的计算量。"),
            Case(([], 5, 1), (0, []), "Empty queue.", "空队列。"),
            Case(([1, 9], 8, 1), ValueError, "One job cannot fit.", "有单条任务超过容量。"),
            Case(([1, 0], 3, 0), ValueError, "Lengths must be positive.", "长度必须为正。"),
            Case(([], 0, 1), ValueError, "Capacity must be positive.", "容量必须为正。"),
            Case(([], 1, -1), ValueError, "Negative launch cost.", "启动开销不能为负。"),
        ] + [
            Case((seq, cap, fee), _all_cuts(seq, cap, fee),
                 "Compare all cuts in the original order.", "按原顺序比较所有切分方案。")
            for seq, cap, fee in [
                ([2, 5, 2, 2, 6], 12, 3), ([4, 3, 1, 2, 6, 1], 10, 7),
                ([1, 5, 1, 5, 1, 5], 7, 2), ([3, 2, 3, 1, 2], 9, 0),
            ]
        ],
    ),
}
