# TikTok Interview Practice · 02 Reverse Nodes in K-Group

[Related practice and self-checks](../study/01-algorithms.md#updating-state-and-rewiring-pointers)

**MLE / SWE · Hard.** The practice material rates the frequency as Medium, with the latest report dated 2026-08-06. The problem appeared in phone screens and onsite coding rounds.

Given the head of an acyclic singly linked list and a positive integer `k`, rewrite the `next` pointers in place and return the new head. Values can repeat. Before coding, confirm whether to reverse the nodes within each group or reverse the order of the groups, and ask how to handle a final group with fewer than `k` nodes. The list `1 → 2 → 3 → 4 → 5` with `k=3` illustrates the three conventions.

| Version | Result |
| --- | --- |
| Reverse within groups and keep the short final group in its original order | `3 → 2 → 1 → 4 → 5` |
| Reverse within groups, including the short final group | `3 → 2 → 1 → 5 → 4` |
| Reverse the order of the groups only, counting the short final group as a group | `4 → 5 → 1 → 2 → 3` |

LeetCode 25 uses the first convention. For the warm-up exercise of reversing the whole list, call `reverse_segment(head)` directly. [LC 25](https://leetcode.com/problems/reverse-nodes-in-k-group/)

## Python Implementation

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
    # Reverse only [first, stop), connecting the original group head to stop.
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
        before = first  # The original group head is now the group tail.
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
        tail.next = result  # Prepend the entire group with its internal links intact.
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

# Check node identity and links even when the values are equal.
first, second = ListNode(4), ListNode(4)
first.next = second
assert reverseKGroup(first, 2) is second
assert second.next is first and first.next is None
```

When reversing within a group, save both its original head and the next group's head before changing any pointers. Initialize the predecessor to the next group's head so that the original head connects to it as it becomes the tail. When reversing only the group order, save the next group's head and then prepend the entire current group to the processed portion. Both algorithms reuse the original nodes, take `O(n)` time, and use `O(1)` extra space. The set in the test helper catches cycles that would otherwise make an assertion hang.

For the previous exercise, see [01 · Self-Attention and Binary Cross-Entropy](01-self-attention-and-cross-entropy.md).
