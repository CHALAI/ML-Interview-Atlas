# Amazon 面试备考 · 06 广告近期点击计数

[同类练习与自测](../study/01-algorithms.md#时间边界和区间查询)

**RS / MLE · 电面**。材料为 2026-09-11 的一则记录。给定持续到来的 `(ad_id, time)`，支持查询某个广告最近一段时间的点击量。面试先确认时间单位、窗口是否固定、左边界是否计入，以及事件会不会迟到。

## 固定窗口 · 双端队列和计数表

练习约定时间戳以秒计，窗口为 `(now - W, now]`，例如 5 分钟对应 `W = 300`。每次写入的事件时间和每次查询的 `now` 共同组成一条非递减时间线。查询统计截至这次调用已接收的点击，同一秒可收到多条。队列保留窗口内的事件，计数表保存它们按广告汇总的次数。写入和查询前都从队首清除过期事件。

```python
from collections import deque


class RecentClicks:
    def __init__(self, window_seconds: int):
        if window_seconds <= 0:
            raise ValueError("window must be positive")
        self._window = window_seconds
        self._time: int | None = None
        self._events: deque[tuple[int, str]] = deque()
        self._counts: dict[str, int] = {}

    def _advance(self, now: int) -> None:
        if self._time is not None and now < self._time:
            raise ValueError("event and query times must be nondecreasing")
        self._time = now
        cutoff = now - self._window
        while self._events and self._events[0][0] <= cutoff:
            _, ad_id = self._events.popleft()
            self._counts[ad_id] -= 1
            if self._counts[ad_id] == 0:
                del self._counts[ad_id]

    def add(self, ad_id: str, time: int) -> None:
        self._advance(time)
        self._events.append((time, ad_id))
        self._counts[ad_id] = self._counts.get(ad_id, 0) + 1

    def count(self, ad_id: str, now: int) -> int:
        self._advance(now)
        return self._counts.get(ad_id, 0)


clicks = RecentClicks(60)
clicks.add("A", 0)
clicks.add("A", 1)
clicks.add("A", 1)
clicks.add("B", 59)
assert clicks.count("A", 60) == 2  # 0 恰好在左边界，1 的两条都保留。
clicks.add("A", 60)
assert clicks.count("A", 60) == 3  # 右边界计入。
assert clicks.count("A", 61) == 1
assert clicks.count("missing", 61) == 0
assert clicks.count("B", 10_000) == 0
try:
    clicks.add("B", 9_999)
except ValueError:
    pass
else:
    raise AssertionError("the ordered implementation must reject late events")
assert clicks.count("B", 10_000) == 0
```

一次操作若清除 `e` 条记录，期望用时 `O(e + 1)`。每条点击只入队和出队各一次，每个操作的期望摊还时间是 `O(1)`。若当前保留 `A` 条事件，队列和计数表总空间为 `O(A)`。

## 追问 · 每次查询的窗口可以不同

用哈希表把每个广告映射到它的有序时间戳列表。按时间接收时可直接追加。两个 `bisect_right` 分别计算 `≤ now` 与 `≤ now - W` 的位置，减出来正好是窗口里的条数。

```python
from bisect import bisect_right


def count_in_window(times: list[int], now: int, window_seconds: int) -> int:
    if window_seconds <= 0:
        raise ValueError("window must be positive")
    return bisect_right(times, now) - bisect_right(times, now - window_seconds)


times_by_ad = {"A": [0, 1, 1, 58, 60, 70]}
assert count_in_window(times_by_ad["A"], now=60, window_seconds=10) == 2
assert count_in_window(times_by_ad["A"], now=60, window_seconds=60) == 4
```

单次查询为 `O(log n_ad)`，`n_ad` 是该广告保留的点击数。短窗口查询后可能紧接着查长窗口。若查询的 `now` 非递减，可以约定最大回看长度并按它统一回收历史。若允许迟到，先明确何时接受、丢弃或修正已返回的计数，再决定用有序插入还是按事件时间缓冲。直接把迟到的事件追加到 FIFO 尾端会破坏队首过期的前提。

**重试语义。** 基础题把每次 `add` 看成一条独立点击，同一广告同一秒的两次点击都会计数。若消息系统会重放，事件中应另带 `event_id`，按允许重放的时限保留去重状态。用广告 ID 和秒级时间戳去重会吞掉同一秒的真实点击。

上一题见 [05 · GRPO Notebook 练习](05-grpo-notebook-exercise.md)。
