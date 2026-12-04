"""
Exercise 056 — Reverse a List in Blocks of k                [Tier: ◆ Extended]
Chapter 45 · Linked lists · Advanced · Pattern: Segment reversal with a dummy head · Target time: 30 min

Problem
-------
Given a singly linked list and a positive integer k, reverse the nodes in each
consecutive block of exactly k nodes. A trailing block with fewer than k nodes stays
in its original order. Rewire nodes; do not swap values; use O(1) extra space.
(Resembles "Reverse Nodes in k-Group".)

Examples
--------
>>> to_list(solve(build([1, 2, 3, 4, 5]), 2))
[2, 1, 4, 3, 5]
>>> to_list(solve(build([1, 2, 3, 4, 5]), 3))
[3, 2, 1, 4, 5]
>>> to_list(solve(build([1, 2, 3]), 1))
[1, 2, 3]

Constraints
-----------
- 0 <= number of nodes <= 5000
- 1 <= k <= 5000 (k may exceed the length)

Hidden edge cases
-----------------
- k = 1 (no change) and k equal to the length (reverse everything).
- k larger than the length (no change).
- Length an exact multiple of k (no leftover block).

Hints
-----
1. Before reversing a block, check that k nodes actually exist.
2. Keep a pointer to the node *before* the block (`group_prev`). After reversing, the
   block's old first node is its new last node and becomes the next `group_prev`.

Follow-ups
----------
- Also reverse the final short block.
- Reverse alternate blocks (reverse k, skip k, ...).
- Swap nodes in pairs (k = 2) without the general machinery.

Common wrong answers
--------------------
- Reversing the trailing short block.
- Losing the link from the previous block to the new block head.
- Counting k nodes but reversing k + 1 (off-by-one on the stop node).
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
    """Array slices, rebuilt (allocates new nodes)."""
    raise NotImplementedError("TODO")


def solve(head: ListNode | None, k: int) -> ListNode | None:
    """Iterative in-place block reversal."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(head, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for values, k in [([1, 2, 3, 4, 5], 2), ([1, 2, 3, 4, 5], 3), ([1, 2, 3], 1),
                      ([1, 2, 3], 3), ([1, 2], 5), ([], 2), ([1, 2, 3, 4, 5, 6], 2)]:
        print(f"k={k} {values} -> {to_list(solve(build(values), k))}")
    print(f"minimal: {to_list(minimal(build([1, 2, 3, 4, 5, 6, 7]), 3))}")


if __name__ == "__main__":
    main()
