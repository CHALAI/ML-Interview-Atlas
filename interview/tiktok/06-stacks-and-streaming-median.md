# TikTok 面试备考 · 06 MinStack、MaxStack 与流式中位数

[同类练习与自测](../study/01-algorithms.md#状态更新与指针)

**MLE / SWE · Hard**。材料记录频次为 Low，日期为 2026-10-20，出现在电面和现场编码。

**题面。** 设计支持栈顶、最小值和最大值查询的栈，再设计支持任意顺序插入的中位数流。下面的追问允许按插入编号删除。空结构读取抛出 `IndexError`，移除未登记编号时抛出 `KeyError`。

## 最小栈和最大栈

栈里的每条记录存 `(值, 到此为止的最小值, 到此为止的最大值)`。入栈只与旧栈顶的极值比较，出栈后前一个记录的极值自动恢复。两种接口可以共用一个实现，`push` 均摊 `O(1)`，其余各为 `O(1)`。

若要实现 `popMax`，先约定重复最大值中移除最靠近栈顶的一个。将元素放入双向链表维护栈顺序，再把 `(值, 插入序号)` 放入平衡树并指向链表节点。从树中找到并删掉最大键，再从链表中摘掉对应节点。这样 `push`、`pop`、`popMax` 可在 `O(log n)` 内完成，`top` 读链表尾。任意摘除中间节点后，前缀极值栈的记录可能失效。[LC 155 · Min Stack](https://leetcode.com/problems/min-stack/) · [LC 716 · Max Stack](https://leetcode.com/problems/max-stack/)

## 双堆中位数与延迟删除

左堆存较小的一半，用负值模拟最大堆。右堆存较大的一半。保持左边有效元素数等于右边，或恰好多一个，且左边最大值不超过右边最小值。奇数时读左堆顶，偶数时平均两个堆顶。[LC 295 · Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/)

带删除时，每次插入返回一个**唯一编号**。编号表同时标记元素是否存活、位于哪侧，重复值可精确区分。删除先从编号表移除并减去对应侧的有效计数，堆里暂留该条目。重平衡前后都清理无效堆顶，搬运有效元素时同步更新编号表。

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
assert finder.findMedian() == 2  # 第一次删除的 2 与这个 2 是不同编号。
finder.remove(tickets[3])
assert finder.addNum(9) > tickets[-1]
assert finder.findMedian() == 9
```

## 追问速记

- **延迟删除的代价。** 只插入时每次 `O(log n)`。带删除时，读中位数为 `O(1)`，写操作均摊 `O(log M)`，其中 `M` 是物理堆条目数的上界。一次操作可能集中清理很多旧条目。物理条目数可远大于有效元素数。超过阈值时过滤掉无效条目再 `heapify`，控制常驻空间。若要求每次删除都最坏 `O(log n)`，用带编号到堆下标映射的堆，在每次交换时更新映射。
- **MaxStack 加中位数。** 栈记录携带双堆的插入编号。普通 `pop` 或扩展的 `popMax` 删除相应编号。用同一把锁保证链表／栈与双堆在一次写入中一起更新。读写锁下，清理只在写锁内发生，读方可以直接读干净的堆顶。
- **值域固定为 0–100。** 维护 101 个计数，插入与删除各改一个计数。查询最多扫描 101 项累计频次，偶数找两个中间名次。计数数组可跨分片逐项相加，再求全局中位数。
- **内存不够。** 若允许近似分位数，可用蓄水池抽样或 t-digest。分片只报各自的中位数，信息不足以还原全局值。可合并的摘要仍有误差，普通 t-digest 的合并也不能反推任意删除。滑窗可合并分桶摘要，过期的整桶直接丢弃，边界误差用更细的时间桶控制。[t-digest 项目](https://github.com/tdunning/t-digest)

上一题见 [05 · CodeSignal ML / RS 综合 OA](05-codesignal-ml-oa.md)。
