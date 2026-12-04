"""
Exercise 053 — Interleave a List With Its Reverse                [Tier: ◆ Extended]
Chapter 45 · Linked lists · Intermediate · Pattern: Find middle + reverse + merge · Target time: 20 min

Problem
-------
A list holds nodes L0 -> L1 -> ... -> Ln. Rewire it in place into the order
L0 -> Ln -> L1 -> Ln-1 -> L2 -> ... (first, last, second, second-last, ...).
Change pointers only; do not change values. Return nothing; mutate the list.
(Resembles "Reorder List".)

Examples
--------
`reordered(values)` builds the list, calls `solve`, and returns the values.

>>> reordered([1, 2, 3, 4])
[1, 4, 2, 3]
>>> reordered([1, 2, 3, 4, 5])
[1, 5, 2, 4, 3]
>>> reordered([])
[]

Constraints
-----------
- 0 <= number of nodes <= 5 * 10^4
- O(1) extra space for the optimal version.

Hidden edge cases
-----------------
- Empty list, one node, two nodes (already in final order).
- Odd vs even length: the middle node must end up last with `next = None`.
- Forgetting to cut the first half creates a cycle.

Hints
-----
1. The second half, read backwards, is exactly the sequence you interleave.
2. Three classic sub-routines solve it: find the middle, reverse a list, merge alternately.

Follow-ups
----------
- Check whether a list is a palindrome in O(1) space (same middle + reverse steps).
- Restore the second half afterwards so the caller's list is unchanged.
- Do it for a doubly linked list (no reversal needed).

Common wrong answers
--------------------
- Not setting the first half's tail `next` to None, leaving a cycle.
- Choosing the wrong middle for even lengths, so one half is two nodes longer.
- Swapping values instead of nodes (violates the statement).
"""
from __future__ import annotations


class ListNode:
    def __init__(self, val: int = 0, next: ListNode | None = None) -> None:
        self.val = val
        self.next = next


def build(values: list[int]) -> ListNode | None:
    dummy = ListNode()
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def to_list(head: ListNode | None) -> list[int]:
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def brute_force(head: ListNode | None) -> None:
    """Array of node references; rewire with two indices."""
    raise NotImplementedError("TODO")


def _reverse(head: ListNode | None) -> ListNode | None:
    raise NotImplementedError("TODO")


def solve(head: ListNode | None) -> None:
    """Middle, reverse second half, merge alternately — all in place."""
    raise NotImplementedError("TODO")


def reordered(values: list[int], fn=None) -> list[int]:
    head = build(values)
    (fn or solve)(head)
    return to_list(head)


# Minimal interview version
def minimal(head):
    raise NotImplementedError("TODO")


def main() -> None:
    for values in ([1, 2, 3, 4], [1, 2, 3, 4, 5], [], [1], [1, 2], list(range(10))):
        print(f"reorder {values} -> {reordered(values)}")
    print(f"minimal: {reordered([1, 2, 3, 4, 5, 6], minimal)}")


if __name__ == "__main__":
    main()
