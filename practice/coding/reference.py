"""Worked solutions. Try starter.py before reading. / 参考实现，建议先独立完成。"""

from bisect import bisect_right
from fractions import Fraction
from math import exp, fsum


def window(events, span):
    """Only a user's last event decides membership. O(n) time, O(active users) extra space.
    每个用户只需保留最后一次出现的时间，过期时检查它是否已被新记录替代。
    """
    if span <= 0:
        raise ValueError("span must be positive")
    latest = {}
    counts = []
    start = 0
    for i, (now, user) in enumerate(events):
        if i and now < events[i - 1][0]:
            raise ValueError("time moved backwards")
        while start < i and events[start][0] <= now - span:
            old_time, old_user = events[start]
            if latest.get(old_user) == old_time:
                del latest[old_user]
            start += 1
        latest[user] = now
        counts.append(len(latest))
    return counts


def waves(jobs, edges):
    """Freeze the current frontier before unlocking its children. O(E + V log V) time.
    每一轮先固定就绪集合，新解锁的任务留到下一轮。边和顶点共占 O(E + V) 空间。
    """
    children = {job: set() for job in jobs}
    if len(children) != len(jobs):
        raise ValueError("duplicate job")
    remaining = dict.fromkeys(jobs, 0)
    for before, after in edges:
        if before not in children or after not in children:
            raise ValueError("unknown job")
        if after not in children[before]:
            children[before].add(after)
            remaining[after] += 1

    ready = [job for job in jobs if remaining[job] == 0]
    rounds = []
    finished = 0
    while ready:
        rounds.append(sorted(ready))
        finished += len(ready)
        following = []
        for job in ready:
            for child in children[job]:
                remaining[child] -= 1
                if remaining[child] == 0:
                    following.append(child)
        ready = following
    if finished != len(jobs):
        raise ValueError("cycle")
    return rounds


def moments(shards):
    """Accumulate squared deviations from the running mean. O(shards) time, O(1) space.
    总离差平方和包括两组各自的组内离差，以及组均值不同带来的组间离差。
    """
    count = 0
    mean = squared = 0.0
    for size, center, variance in shards:
        if size < 0 or variance < 0:
            raise ValueError("negative size or variance")
        if not size:
            continue
        if not count:
            count, mean, squared = size, center, size * variance
            continue
        total = count + size
        gap = center - mean
        squared += size * variance + gap * gap * (count * size / total)
        mean += gap * (size / total)
        count = total
    return (count, mean, squared / count) if count else (0, 0.0, 0.0)


def threshold(scored, max_fp):
    """Evaluate a complete score group at a time. O(n + s log s) time, O(s) space for s scores.
    先合并同分样本，再从高分向低分扫描。误报数只会增加，超出预算后可以停止。
    """
    if max_fp < 0:
        raise ValueError("negative budget")
    groups = {}
    for score, label in scored:
        if label not in (0, 1):
            raise ValueError("label must be 0 or 1")
        groups.setdefault(score, [0, 0])[label] += 1

    best = (None, 0, 0)
    tp = fp = 0
    for score in sorted(groups, reverse=True):
        negatives, positives = groups[score]
        tp += positives
        fp += negatives
        if fp > max_fp:
            break
        if tp > best[1]:
            best = (score, tp, fp)
    return best


def attention(scores, values, keep):
    """Subtract the visible maximum only. O(QK) time, O(K) extra space.
    每行只对可见的键做稳定的 softmax。缓存长度决定新查询的绝对位置。
    """
    q, k = len(scores), len(values)
    if q > k or len(keep) != k or any(len(row) != k for row in scores):
        raise ValueError("incompatible shapes")
    outputs = []
    for i, row in enumerate(scores):
        visible = [j for j in range(k - q + i + 1) if keep[j]]
        if not visible:
            outputs.append(0.0)
            continue
        peak = max(row[j] for j in visible)
        weights = [exp(row[j] - peak) for j in visible]
        total = fsum(weights)
        outputs.append(fsum(values[j] * (w / total) for j, w in zip(visible, weights)))
    return outputs


def fusion(rankings, k):
    """Exact fractions keep mathematical ties intact. Scan all entries, then sort unique IDs.
    用精确分数保留数学上的并列。先遍历各路，再按总分和 ID 排序。
    """
    if k < 0:
        raise ValueError("negative limit")
    scores = {}
    for ranking in rankings:
        seen = set()
        for rank, name in enumerate(ranking, 1):
            if name not in seen:
                scores[name] = scores.get(name, 0) + Fraction(1, rank)
                seen.add(name)
    return sorted(scores, key=lambda name: (-scores[name], name))[:k]


def asof(updates, requests, ttl):
    """Keep the last write per timestamp, then binary-search distinct times per key.
    同一时刻的写入保留最后一条。按键二分查询。时间 O((U + R) log(U + 1))，额外空间 O(U)。
    """
    if ttl <= 0:
        raise ValueError("ttl must be positive")
    history = {}
    for key, ready, value in updates:
        history.setdefault(key, {})[ready] = value
    times = {key: sorted(versions) for key, versions in history.items()}
    result = []
    for key, now in requests:
        timeline = times.get(key, [])
        index = bisect_right(timeline, now) - 1
        if index < 0 or timeline[index] <= now - ttl:
            result.append(None)
        else:
            result.append(history[key][timeline[index]])
    return result


def batches(lengths, capacity, launch_cost):
    """Solve suffixes. The first differing cut settles the last tie. O(n²) time, O(n) space.
    从后往前求每个后缀的最优方案。总代价和批次数都相同时，优先选择更小的第一刀。
    """
    if capacity <= 0 or launch_cost < 0 or any(x <= 0 or x > capacity for x in lengths):
        raise ValueError("invalid or infeasible batch")
    n = len(lengths)
    plans = [None] * (n + 1)
    plans[n] = (0, 0, n)
    for start in range(n - 1, -1, -1):
        longest = 0
        for end in range(start + 1, n + 1):
            longest = max(longest, lengths[end - 1])
            padded = longest * (end - start)
            if padded > capacity:
                break
            cost, count, _ = plans[end]
            candidate = (padded + launch_cost + cost, count + 1, end)
            if plans[start] is None or candidate < plans[start]:
                plans[start] = candidate
    ends = []
    index = 0
    while index < n:
        index = plans[index][2]
        ends.append(index)
    return plans[0][0], ends
