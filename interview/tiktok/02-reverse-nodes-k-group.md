# TikTok 面试备考 · 02 K 个一组反转链表

[同类练习与自测](../study/01-algorithms.md#状态更新与指针)

**MLE / SWE · Hard**。材料记录频次为 Medium，最近一次为 2026-08-06，出现在电面和现场编码。

给定无环单链表的头节点和正整数 `k`，原地改写 `next` 并返回新头。节点值可以重复。开写前确认是反转各组内部，还是反转组的排列顺序，以及最后不足 `k` 个节点的组如何处理。下面用 `1 → 2 → 3 → 4 → 5`、`k=3` 区分三种约定。

| 版本 | 结果 |
| --- | --- |
| 组内反转，尾组不足 `k` 时保留 | `3 → 2 → 1 → 4 → 5` |
| 组内反转，尾组也反转 | `3 → 2 → 1 → 5 → 4` |
| 只反转组的顺序，尾组也作为一组 | `4 → 5 → 1 → 2 → 3` |

LeetCode 25 使用第一种约定。热身题「反转整条链表」可直接调用下方的 `reverse_segment(head)`。[LC 25](https://leetcode.com/problems/reverse-nodes-in-k-group/)

## Python 实现

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def from_list(values):
    dummy = tail = ListNode()
    for value in values:
        tail.next = ListNode(value)
        tail = tail.next
    return dummy.next


def to_list(head):
    values, seen = [], set()
    while head is not None:
        if head in seen:
            raise ValueError("cycle detected")
        seen.add(head)
        values.append(head.val)
        head = head.next
    return values


def reverse_segment(first, stop=None):
    # 只反转 [first, stop)，让原组头接回 stop。
    previous = stop
    while first is not stop:
        following = first.next
        first.next = previous
        previous, first = first, following
    return previous


def reverseKGroup(head, k, *, reverse_tail=False):
    if k <= 0:
        raise ValueError("k must be positive")
    dummy = before = ListNode(next=head)
    while before.next is not None:
        tail, count = before, 0
        while count < k and tail.next is not None:
            tail = tail.next
            count += 1
        if count < k and not reverse_tail:
            break

        first, stop = before.next, tail.next
        before.next = reverse_segment(first, stop)
        before = first  # 原组头已经成为组尾
    return dummy.next


def reverse_group_order(head, k):
    if k <= 0:
        raise ValueError("k must be positive")
    result = None
    while head is not None:
        tail, count = head, 1
        while count < k and tail.next is not None:
            tail = tail.next
            count += 1

        following = tail.next
        tail.next = result  # 整组接到结果前面，组内边保持原样
        result, head = head, following
    return result


values = [1, 2, 3, 4, 5]
assert to_list(reverse_segment(from_list(values))) == [5, 4, 3, 2, 1]
assert to_list(reverseKGroup(from_list(values), 3)) == [3, 2, 1, 4, 5]
assert to_list(reverseKGroup(from_list(values), 3, reverse_tail=True)) == [3, 2, 1, 5, 4]
assert to_list(reverseKGroup(from_list(values), 1)) == values
assert to_list(reverseKGroup(from_list(values), 8)) == values
assert to_list(reverseKGroup(from_list(values), 8, reverse_tail=True)) == values[::-1]
assert to_list(reverse_group_order(from_list(values), 3)) == [4, 5, 1, 2, 3]
assert to_list(reverse_group_order(from_list(values), 1)) == values[::-1]
assert to_list(reverse_group_order(from_list(values), 8)) == values
assert reverseKGroup(None, 3) is None
assert reverse_group_order(None, 3) is None

# 值相同也检查节点身份和链接。
first, second = ListNode(4), ListNode(4)
first.next = second
assert reverseKGroup(first, 2) is second
assert second.next is first and first.next is None
```

组内反转的关键是改指针前保留原组头和下一组头。令反转的前驱从下一组头开始，可以让原组头在变成组尾时直接接回去。只反转组顺序时，先保存下一组头，再把当前整组接到已处理部分的前面。两个算法都重用原节点，时间 `O(n)`，额外空间 `O(1)`。测试辅助函数里的集合用来防止有环时断言卡住。

上一题见 [01 · 手写注意力与二元交叉熵](01-self-attention-and-cross-entropy.md)。
