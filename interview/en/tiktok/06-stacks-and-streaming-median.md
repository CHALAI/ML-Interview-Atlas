# TikTok Interview Practice · 06 MinStack, MaxStack, and Streaming Median

[Related practice and self-checks](../study/01-algorithms.md#updating-state-and-rewiring-pointers)

**MLE / SWE · Hard.** The notes rate the frequency as low and list 2026-10-20 as the report date. This exercise appeared in phone screens and on-site coding rounds.

**Problem.** Design a stack that supports top, minimum, and maximum queries, then design a median finder that accepts insertions in any order. The follow-up also allows deletion by insertion ID. Reading from an empty structure raises `IndexError`. Removing an unregistered ID raises `KeyError`.

## Min Stack and Max Stack

Each stack entry stores `(value, minimum through this entry, maximum through this entry)`. On a push, compare the new value with the two extrema at the old top. A pop exposes the previous entry and restores its extrema. The two interfaces can share an implementation. The `push` operation takes amortized `O(1)` time, and each other operation takes `O(1)` time.

For `popMax`, remove the occurrence closest to the top when the maximum is repeated. Store the elements in a doubly linked list to maintain stack order. Put each `(value, insertion ID)` key in a balanced tree with a pointer to its list node. Find and remove the maximum key from the tree, then unlink the corresponding list node. This gives `O(log n)` time for `push`, `pop`, and `popMax`. The `top` operation reads the tail of the list. Removing an arbitrary interior node can invalidate the stored prefix extrema in the original stack design. [LC 155 · Min Stack](https://leetcode.com/problems/min-stack/) · [LC 716 · Max Stack](https://leetcode.com/problems/max-stack/)

## Two-Heap Median with Lazy Deletion

The left heap holds the smaller half and uses negated values to simulate a max-heap. The right heap holds the larger half. Keep the left heap's live element count equal to the right heap's count or exactly one higher. The largest value on the left must be at most the smallest value on the right. For an odd count, return the left heap's root. For an even count, average both roots. [LC 295 · Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/)

To support deletion, return a **unique ID** for each insertion. The ID map tracks which entries are live and which heap holds them, so equal values can be removed individually. On deletion, remove the entry from the ID map and decrement the corresponding live count. The heap entry stays in place until it reaches the root. Prune stale roots before and after rebalancing, and update the map when you move a live entry between heaps.

```python
from heapq import heappop, heappush


class MinMaxStack:
    def __init__(self):
        self.entries = []

    def push(self, value):
        if self.entries:
            _, minimum, maximum = self.entries[-1]
            self.entries.append((value, min(minimum, value), max(maximum, value)))
        else:
            self.entries.append((value, value, value))

    def pop(self):
        return self.entries.pop()[0]

    def top(self):
        return self.entries[-1][0]

    def getMin(self):
        return self.entries[-1][1]

    def getMax(self):
        return self.entries[-1][2]


class MedianFinder:
    LOWER, UPPER = 0, 1

    def __init__(self):
        self.heaps = ([], [])
        self.sizes = [0, 0]
        self.owner = {}  # live ticket -> heap side
        self.next_ticket = 0

    def _prune(self, side):
        heap = self.heaps[side]
        while heap and heap[0][1] not in self.owner:
            heappop(heap)

    def _rebalance(self):
        lower, upper = self.LOWER, self.UPPER
        self._prune(lower)
        self._prune(upper)
        if self.sizes[lower] > self.sizes[upper] + 1:
            src, dst = lower, upper
        elif self.sizes[lower] < self.sizes[upper]:
            src, dst = upper, lower
        else:
            return
        encoded, ticket = heappop(self.heaps[src])
        heappush(self.heaps[dst], (-encoded, ticket))
        self.sizes[src] -= 1
        self.sizes[dst] += 1
        self.owner[ticket] = dst
        self._prune(src)

    def addNum(self, num):
        ticket = self.next_ticket
        self.next_ticket += 1
        lower = self.heaps[self.LOWER]
        if not lower or num <= -lower[0][0]:
            side, encoded = self.LOWER, -num
        else:
            side, encoded = self.UPPER, num
        heappush(self.heaps[side], (encoded, ticket))
        self.owner[ticket] = side
        self.sizes[side] += 1
        self._rebalance()
        return ticket

    def remove(self, ticket):
        side = self.owner.pop(ticket)
        self.sizes[side] -= 1
        self._rebalance()

    def findMedian(self):
        if not self.owner:
            raise IndexError("no active values")
        low = -self.heaps[self.LOWER][0][0]
        if self.sizes[self.LOWER] > self.sizes[self.UPPER]:
            return low
        return (low + self.heaps[self.UPPER][0][0]) / 2


stack = MinMaxStack()
for value in [3, 1, 5, 5]:
    stack.push(value)
assert stack.getMin() == 1 and stack.getMax() == 5
assert stack.pop() == 5 and stack.top() == 5

finder = MedianFinder()
tickets, medians = [], []
for value in [5, 2, 10, 2, 8]:
    tickets.append(finder.addNum(value))
    medians.append(finder.findMedian())
assert medians == [5, 3.5, 5, 3.5, 5]
finder.remove(tickets[1])
assert finder.findMedian() == 6.5
finder.remove(tickets[2])
assert finder.findMedian() == 5
for ticket in (tickets[0], tickets[4]):
    finder.remove(ticket)
assert finder.findMedian() == 2  # The two occurrences of 2 have different IDs.
finder.remove(tickets[3])
assert finder.addNum(9) > tickets[-1]
assert finder.findMedian() == 9
```

## Common Follow-ups

- **Cost of lazy deletion.** In an insert-only stream, each insertion takes `O(log n)` time. With deletion, reading the median takes `O(1)` time, and writes take amortized `O(log M)` time, where `M` is an upper bound on the number of entries physically stored in the heaps. A single operation may prune many stale entries at once. The heaps can hold far more entries than are live. When the entry count exceeds a threshold, filter out stale entries and call `heapify` to bound persistent space use. For worst-case `O(log n)` deletion, use heaps with an ID-to-index map and update it on each swap.
- **MaxStack with median queries.** Store each insertion's heap ID in its stack entry. A regular `pop` or the extended `popMax` removes that ID from the median finder. Use a single lock so each write updates the list or stack and both heaps together. With a reader-writer lock, prune only while holding the write lock so readers can read valid roots directly.
- **Fixed value range of 0–100.** Maintain 101 counts. Each insertion or deletion changes one count. For a query, scan at most 101 counts and accumulate frequencies. For an even number of values, find the two middle ranks. Add the count arrays element by element across shards to find the global median.
- **Limited memory.** If approximate quantiles are acceptable, use reservoir sampling or a t-digest. Medians reported separately by each shard give too little information to reconstruct the global median. Mergeable summaries still have error, and an ordinary t-digest merge cannot be reversed to delete an arbitrary entry. For a sliding window, merge summaries by time bucket and drop expired buckets whole. Finer buckets reduce the error at the window boundary. [t-digest project](https://github.com/tdunning/t-digest)

For the previous exercise, see [05 · CodeSignal ML / RS Online Assessment](05-codesignal-ml-oa.md).
