"""
Exercise 052 — Remove the k-th Node From the End                [Tier: ★ Core]
Chapter 45 · Linked lists · Intermediate · Pattern: Two pointers with a fixed gap · Target time: 12 min

Problem
-------
Given the head of a singly linked list and an integer k (1-indexed, counted from the
tail), unlink the k-th node from the end and return the head of the resulting list.
Aim for a single pass. (Resembles "Remove Nth Node From End of List".)

Examples
--------
>>> to_list(solve(build([1, 2, 3, 4, 5]), 2))
[1, 2, 3, 5]
>>> to_list(solve(build([1]), 1))
[]
>>> to_list(solve(build([1, 2]), 2))
[2]

Constraints
-----------
- 1 <= number of nodes <= 10^5
- 1 <= k <= number of nodes

Hidden edge cases
-----------------
- Removing the head (k equals the length) — the head pointer itself changes.
- A one-node list becomes empty.
- Removing the last node (k = 1).

Hints
-----
1. If one pointer starts k steps ahead of another and both move together, where is the
   trailing pointer when the leader falls off the end?
2. A dummy node before the head makes "remove the head" an ordinary case.

Follow-ups
----------
- Return the k-th node from the end without removing it.
- What if k may exceed the length? Return the list unchanged and say so.
- Remove every node whose value equals a target (dummy head again).

Common wrong answers
--------------------
- Starting both pointers at the head without a dummy, then crashing when k == length.
- Off-by-one: advancing the leader k steps instead of k + 1 from the dummy.
- Returning the original `head` after the head was removed.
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


def brute_force(head: ListNode | None, k: int) -> ListNode | None:
    """Two passes: count, then walk to the predecessor."""
    raise NotImplementedError("TODO")


def solve(head: ListNode | None, k: int) -> ListNode | None:
    """One pass: keep a gap of k nodes between lead and trail."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(head, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for values, k in [([1, 2, 3, 4, 5], 2), ([1], 1), ([1, 2], 2), ([1, 2], 1), ([9, 8, 7], 3)]:
        print(f"remove {k}-th from end of {values} -> {to_list(solve(build(values), k))}")
    print(f"minimal: {to_list(minimal(build([1, 2, 3, 4, 5]), 5))}")


if __name__ == "__main__":
    main()
