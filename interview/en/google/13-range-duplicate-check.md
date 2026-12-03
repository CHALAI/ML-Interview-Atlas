# Google Interview Prep · 13 Constant-Time Range Duplicate Queries

[Related practice and self-checks](../study/01-algorithms.md#sliding-windows-runs-and-rings)

**Coding exercise · MLE/SWE · Medium**. The source report is dated 2026-09-29. This exercise assumes frequent queries and infrequent updates.

Given an integer array, repeatedly answer whether all elements in a zero-indexed inclusive range `[l, r]` are distinct. The direct approach scans from `l` to `r` and tracks seen values in a set, returning as soon as it finds a duplicate. In the worst case, it scans the entire range and takes `O(r - l + 1)` time and extra space.

## Precompute the left boundary for each right endpoint

Use a sliding window to maintain the longest range ending at `r` with distinct elements. Let `left[r]` be its left endpoint. When you add `a[r]`, start with the previous window's left boundary. If the previous occurrence of `a[r]` is at position `prev` and still lies inside the window, advance the boundary to `prev + 1`. Use `prev = -1` for a value you have never seen. The recurrence is `left[r] = max(left[r - 1], prev + 1)`, with an initial boundary of 0. In one pass, use a dictionary to track the most recent position of each value. Look up the old position before recording `r`.

To answer a query for `[l, r]`, read only `left[r]`. Starting at that boundary or farther right gives a range with distinct elements. Extending farther left introduces a duplicate. The query therefore reduces to `l >= left[r]`. For example, `[1, 2, 2, 1]` yields `left = [0, 0, 2, 2]`. When you reach the last `1`, its previous occurrence is at index 0. The left boundary stays at 2 because moving it to 1 would put both copies of `2` back in the window.

## Python implementation

`is_unique(l, r)` returns whether every value in the range is distinct and requires `0 <= l <= r < n`. `update(index, value)` requires `0 <= index < n`. Invalid indices and empty ranges raise `IndexError`. The constructor copies the input, so later changes to the original list have no effect on queries.

```python
class RangeDuplicateCheck:
    def __init__(self, values: list[int]):
        self._values = values.copy()
        self._left = self._build_left()

    def _build_left(self) -> list[int]:
        last_seen: dict[int, int] = {}
        left = []
        start = 0
        for r, value in enumerate(self._values):
            start = max(start, last_seen.get(value, -1) + 1)
            left.append(start)
            last_seen[value] = r
        return left

    def is_unique(self, l: int, r: int) -> bool:
        if not 0 <= l <= r < len(self._values):
            raise IndexError("invalid inclusive range")
        return l >= self._left[r]

    def update(self, index: int, value: int) -> None:
        if not 0 <= index < len(self._values):
            raise IndexError("index out of range")
        self._values[index] = value
        self._left = self._build_left()


values = [1, 2, 2, 1]
check = RangeDuplicateCheck(values)
assert check.is_unique(2, 3)
assert not check.is_unique(1, 3)
assert check.is_unique(1, 1)
values[2] = 3
assert not check.is_unique(0, 2)
check.update(2, 3)
assert check.is_unique(0, 2)
assert not check.is_unique(0, 3)

check = RangeDuplicateCheck([1, 2, 3, 4])
assert check.is_unique(0, 3)
check.update(1, 1)
assert not check.is_unique(0, 3)  # An early update can affect distant right endpoints.
assert check.is_unique(1, 3)
```

Preprocessing takes `O(n)` time under the average-case cost of hash table operations and uses `O(n)` space. Each query takes `O(1)` time. Changing a value can change `prev` at the updated position and at the next occurrences of both the old and new values. The prefix maximum can propagate those changes to many later entries in `left`, so each update rebuilds the array in `O(n)` time and `O(n)` space.

**How to verify.** After each update, pick any right endpoint and move the left endpoint from that position toward 0. The query result should start at `True` and switch to `False` at most once. Check the boundary against the direct implementation `len(set(values[l:r+1])) == r-l+1`.

See the previous exercise, [12 · Find All Bad Pairs with runTest](12-find-all-bad-pairs.md).
