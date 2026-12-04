"""
Exercise 070 — Does One Tree Appear Inside Another?                [Tier: ★ Core]
Chapter 45 · Trees · Intermediate · Pattern: Subtree fingerprints (canonical ids / serialization) · Target time: 20 min

Problem
-------
Given two binary trees `big` and `small`, return True if `big` contains a node whose
entire subtree is identical to `small` (same shape and same values, all the way down to
the leaves). An empty `small` is contained in every tree.
(Resembles the well-known "Subtree of Another Tree" problem.)

Examples
--------
>>> solve(build_tree([3, 4, 5, 1, 2]), build_tree([4, 1, 2]))
True
>>> solve(build_tree([3, 4, 5, 1, 2, None, None, None, None, 0]), build_tree([4, 1, 2]))
False
>>> solve(build_tree([12]), build_tree([2]))
False

Constraints
-----------
- 0 <= nodes in big <= 10^4, 0 <= nodes in small <= 10^3
- Values are integers (possibly negative, possibly multi-digit); trees may be deep.

Hidden edge cases
-----------------
- A match must continue to the leaves: [4, 1, 2] is not a subtree if big's 2 has a child.
- Serializing without separators makes "12" look like it contains "2".
- Serializing without null markers confuses different shapes with the same preorder.
- small empty -> True; big empty and small not -> False.

Hints
-----
1. Two subtrees are identical exactly when their structures, written out with null
   markers, are identical.
2. Give every distinct subtree shape a small integer id: id = table[(val, id(left),
   id(right))]. Then "small occurs in big" means "small's id is among big's ids".

Follow-ups
----------
- Find all duplicate subtrees in one tree (the same id table: ids seen twice).
- Count how many times small occurs in big.
- Match with wildcards (a node in small that matches any subtree).

Common wrong answers
--------------------
- Returning True when small matches only the top part of a subtree of big.
- Serializing as "12" + "3" without separators or null markers.
- Recursing in the identical-tree check on deep trees without considering the stack.
"""
from __future__ import annotations

from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: TreeNode | None = None,
                 right: TreeNode | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def build_tree(values: list[int | None]) -> TreeNode | None:
    """Level-order list with None for missing children -> tree."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def _same(a: TreeNode | None, b: TreeNode | None) -> bool:
    raise NotImplementedError("TODO")


def brute_force(big: TreeNode | None, small: TreeNode | None) -> bool:
    """Try every node of big as the root of a match. O(n * m)."""
    raise NotImplementedError("TODO")


def _subtree_ids(root: TreeNode | None, table: dict) -> list[int]:
    """Iterative postorder; returns the canonical id of every subtree (root's id last)."""
    raise NotImplementedError("TODO")


def solve(big: TreeNode | None, small: TreeNode | None) -> bool:
    """Canonical ids: small's root id must appear among big's subtree ids."""
    raise NotImplementedError("TODO")


# Minimal interview version (serialization with separators and null markers)
def minimal(big, small):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        ([3, 4, 5, 1, 2], [4, 1, 2]),
        ([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]),
        ([12], [2]),
        ([1, 1], [1]),
        ([], []),
        ([], [1]),
        ([1, 2, 3], []),
        ([-1, -2, None, -3], [-2, -3]),
    ]
    for b, s in cases:
        print(f"big={b} small={s} -> {solve(build_tree(b), build_tree(s))}")
    deep = node = TreeNode(0)
    for i in range(1, 10_000):
        node.left = TreeNode(i % 3)
        node = node.left
    print(f"deep chain of 10000, small [2, 0] -> {solve(deep, build_tree([2, 0]))}")
    print(f"minimal: {minimal(build_tree([3, 4, 5, 1, 2]), build_tree([4, 1, 2]))}")


if __name__ == "__main__":
    main()
