# Apple 面试备考 · 13 支持快照的键值存储

[同类练习与自测](../study/01-algorithms.md#时间边界和区间查询)

**MLE · 单次报告**。材料日期为 2025-12-09，出现在电面或现场系统设计轮。

**编码练习。** 实现 `SnapshotMap`。`put` 写当前值，`get` 读当前值。`snapshot()` 返回从 0 开始的 ID 并冻结这一刻的状态，必须是 `O(1)`。`getSnapshot(id, key)` 读指定快照，键在当时未设置就返回空字符串。按题设，查询的快照 ID 已经创建。

## 每个键只记它变过的版本

把 **下一次快照 ID** 同时当作当前写入代号。每个键保存按代号递增的 `(id, value)` 列表。两次快照之间的多次写入只需要保留最后一次，因此如果列表尾部的代号等于当前代号，直接覆盖尾项。拍快照只需把当前代号交给调用者，并将内部计数器加一。以后所有写入的代号都更大，已拍下的记录不会再被覆盖。

历史查询只需找出 `id <= 查询 ID` 的最后一条记录。比如某键只在代号 0 和 3 写过，读快照 2 就返回代号 0 的值。这里用 `bisect_right` 在代号上二分，再向左取一项。[Python bisect 文档](https://docs.python.org/3/library/bisect.html)

正确性来自两个不变量。每个键的代号严格递增，且只有当前代号的尾项可被修改。创建快照后，任何后续写入的代号都大于这个快照的 ID，所以二分命中的最后一个有效版本不会被后续写入改变。

## Python 实现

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

设 `U` 为所查键保存的版本数。在哈希查键平均 `O(1)` 的前提下，`put` 均摊 `O(1)`，`get` 平均 `O(1)`，`getSnapshot` 为 `O(log(U+1))`，`snapshot` 只改计数器，耗时 `O(1)`。空间与实际保存的版本条数成正比。若面试官要求查到键后写入也是**严格最坏** `O(log U)`，可把每键数组换成 Java `TreeMap<Integer, String>`，用 `put` 写当前代号、`lastEntry` 取最新、`floorEntry` 查历史。题目若扩展到并发，先让写入与快照递增按同一顺序生效，再保护对历史列表的并发读写。[Java TreeMap 文档](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/TreeMap.html)

**追问 · 删除过期快照后怎么回收历史？** 若只允许读 `min_live_id` 及之后的快照，每个键保留 `min_live_id` 处可见的最后一个版本和所有后续版本。比如快照从 5 开始保留，某键只在 2、7 写过，必须保留代号 2 的值供快照 5 和 6 查询。回收前要与仍在执行的历史读约定一致的可见范围。

上一题见 [12 · App Store 搜索系统设计](12-app-store-search.md)。
