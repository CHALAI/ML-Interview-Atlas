# Apple Interview Prep · 13 Key-Value Store with Snapshots

[Related practice and self-checks](../study/01-algorithms.md#time-boundaries-and-interval-queries)

**MLE · single candidate report.** The report is dated 2025-12-09 and places the exercise in a phone screen or onsite system design round.

**Coding exercise.** Implement `SnapshotMap`. `put` sets the current value and `get` reads it. `snapshot()` returns an ID starting at 0, freezes the current state, and must run in `O(1)`. `getSnapshot(id, key)` reads from the specified snapshot and returns an empty string if the key was unset at the time. Assume every snapshot ID used in a query has already been created.

## Store only the versions where a key was written

Use the **next snapshot ID** as the version number for current writes. Each key stores a list of `(id, value)` pairs ordered by increasing ID. Only the last write between two snapshots matters, so overwrite the last entry if it already uses the current ID. To take a snapshot, return the current ID and increment the internal counter. Future writes use higher IDs, preserving all snapshotted entries.

To look up a historical value, find the last entry with an ID at most the requested ID. For example, if a key was written only at IDs 0 and 3, querying snapshot 2 returns the value at ID 0. Use `bisect_right` to binary-search the IDs and then step one entry to the left. [Python bisect documentation](https://docs.python.org/3/library/bisect.html)

Two invariants establish correctness. The IDs for each key are strictly increasing, and only the last entry can change while it uses the current ID. Every write after a snapshot uses an ID greater than that snapshot's ID, so later writes cannot change the last valid version found by binary search.

## Python implementation

```python
from bisect import bisect_right
from operator import itemgetter


class SnapshotMap:
    def __init__(self):
        self._next_id = 0
        self._history: dict[str, list[tuple[int, str]]] = {}

    def put(self, key: str, value: str) -> None:
        versions = self._history.setdefault(key, [])
        entry = (self._next_id, value)
        if versions and versions[-1][0] == self._next_id:
            versions[-1] = entry
        else:
            versions.append(entry)

    def get(self, key: str) -> str:
        versions = self._history.get(key)
        return versions[-1][1] if versions else ""

    def snapshot(self) -> int:
        current_id = self._next_id
        self._next_id += 1
        return current_id

    def getSnapshot(self, snapId: int, key: str) -> str:
        if not 0 <= snapId < self._next_id:
            raise IndexError("snapshot does not exist")
        versions = self._history.get(key, ())
        after = bisect_right(versions, snapId, key=itemgetter(0))
        return versions[after - 1][1] if after else ""


store = SnapshotMap()
assert store.snapshot() == 0
store.put("a", "old")
store.put("a", "v1")
assert store.snapshot() == 1
assert store.snapshot() == 2
store.put("a", "v2")
assert store.get("a") == "v2"
assert store.getSnapshot(0, "a") == ""
assert store.getSnapshot(1, "a") == "v1"
assert store.getSnapshot(2, "a") == "v1"
assert store.getSnapshot(2, "missing") == ""
assert store.snapshot() == 3
assert store.getSnapshot(3, "a") == "v2"
```

Let `U` be the number of versions stored for the key being accessed. Assuming average `O(1)` hash lookups, `put` takes amortized `O(1)`, `get` takes average `O(1)`, and `getSnapshot` takes `O(log(U+1))`. `snapshot` only updates the counter and takes `O(1)`. Space is proportional to the number of version entries stored. If the interviewer requires a **strict worst-case** `O(log U)` write after finding the key, replace each key's array with a Java `TreeMap<Integer, String>`. Use `put` to write at the current version, `lastEntry` to read the latest value, and `floorEntry` for a historical lookup. For concurrent access, first ensure that writes and snapshot counter increments take effect in a single order, then protect concurrent reads and writes to the history lists. [Java TreeMap documentation](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html)

**Follow-up · How can you reclaim history after old snapshots expire?** If readers can access snapshots starting at `min_live_id`, keep the last version visible at `min_live_id` and all later versions for each key. Suppose you retain snapshots from 5 onward and a key was written only at 2 and 7. Keep version 2 to serve lookups for snapshots 5 and 6. Before reclaiming entries, ensure the visibility range is consistent with historical reads already in progress.

See the previous note, [12 · App Store Search System Design](12-app-store-search.md).
