"""Edit these functions, then run check.py with a task name.

在这里作答。用 check.py 加上函数名来检查单题。完整约定见 README.zh-CN.md。
"""

# Add standard-library imports here. / 在这里导入需要的 Python 标准库。


def window(events: list[tuple[int, str]], span: int) -> list[int]:
    """After each (time, user), count distinct users in (time - span, time].
    每读入一条事件，统计左开右闭时间窗口内的不同用户数。
    """
    raise NotImplementedError


def waves(jobs: list[str], edges: list[tuple[str, str]]) -> list[list[str]]:
    """Return sorted parallel refresh rounds for (prerequisite, consumer) edges.
    边从前置任务指向使用其结果的任务。按轮次返回可并行执行的任务，每轮排序。
    """
    raise NotImplementedError


def moments(shards: list[tuple[int, float, float]]) -> tuple[int, float, float]:
    """Merge (count, mean, population variance) triples without raw samples.
    只给出各分片的样本量、均值和总体方差，求合并后的三个统计量。
    """
    raise NotImplementedError


def threshold(scored: list[tuple[int, int]], max_fp: int) -> tuple[int | None, int, int]:
    """Choose a cutoff for score >= cutoff. Return (cutoff, TP, FP).
    在误报预算下选择分数下限，返回阈值、真阳性数和假阳性数。
    """
    raise NotImplementedError


def attention(scores: list[list[float]], values: list[float], keep: list[bool]) -> list[float]:
    """Apply causal attention to the final Q queries among K keys. True keeps a key.
    对最后 Q 个查询计算因果注意力。共有 K 个键，True 表示该键可用。
    """
    raise NotImplementedError


def fusion(rankings: list[list[str]], k: int) -> list[str]:
    """Combine sources by reciprocal rank. Each ID contributes once per source.
    用排名的倒数合并多路召回，每个候选在每一路只计一次分。
    """
    raise NotImplementedError


def asof(
    updates: list[tuple[str, int, int | None]],
    requests: list[tuple[str, int]],
    ttl: int,
) -> list[int | None]:
    """Replay feature updates available at each request, honoring expiry and deletion.
    按每次请求的时间还原当时可用的特征，考虑过期与删除。
    """
    raise NotImplementedError


def batches(lengths: list[int], capacity: int, launch_cost: int) -> tuple[int, list[int]]:
    """Minimize padded work plus launch costs in input order. Return cost and exclusive ends.
    保持输入顺序，最小化补齐后的计算量与启动开销之和。返回总代价及各批次的右开端点。
    """
    raise NotImplementedError
