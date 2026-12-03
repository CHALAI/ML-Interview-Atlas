# Amazon Interview Prep · 06 Counting Recent Ad Clicks

[Related practice and self-checks](../study/01-algorithms.md#time-boundaries-and-interval-queries)

**RS / MLE · Phone screen.** Based on a report dated September 11, 2026. Given a stream of `(ad_id, time)` events, support queries for an ad's click count over a recent time window. Confirm the time unit, whether the window size is fixed, whether the left endpoint is included, and whether events can arrive late.

## Fixed window with a deque and a count map

Use timestamps measured in seconds and the window `(now - W, now]`. For example, a five-minute window has `W = 300`. The timestamp of every event write and the `now` of every query form a single nondecreasing timeline. A query counts clicks received by the time it is called. Several clicks can arrive in the same second. Keep events in the window in a deque and store their per-ad totals in the count map. Before a write or query, remove expired events from the front of the deque.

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
assert clicks.count("A", 60) == 2  # Time 0 is at the left endpoint. Both events at time 1 remain.
clicks.add("A", 60)
assert clicks.count("A", 60) == 3  # The right endpoint is included.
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

An operation that removes `e` records takes `O(e + 1)` expected time. Each click enters and leaves the queue at most once, so the expected amortized time per operation is `O(1)`. With `A` events retained, the deque and the count map use `O(A)` total space.

## Follow-up · The window can vary by query

Use a hash map from each ad to its sorted list of timestamps. If events arrive in time order, append each timestamp directly. Two calls to `bisect_right` count positions with timestamps `≤ now` and `≤ now - W`, respectively. Their difference is the number of clicks in the window.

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

A query takes `O(log n_ad)` time, where `n_ad` is the number of retained clicks for that ad. A long-window query can arrive immediately after a short-window query. If the query times `now` are nondecreasing, choose a maximum lookback and use it to expire history. If late events are allowed, first define when to accept or drop them and when to revise counts that have already been returned. Then choose between ordered insertion and buffering by event time. Appending a late event directly to the FIFO queue breaks the ordering needed to expire records from the front.

**Retry semantics.** The base exercise treats each `add` call as a separate click, so two clicks on the same ad in the same second both count. If the messaging system can replay events, include an `event_id` and keep deduplication state for the permitted replay period. Deduplicating by ad ID and second-resolution timestamp drops genuine clicks that occur in the same second.

Previous exercise → [05 · GRPO Notebook Exercise](05-grpo-notebook-exercise.md).
