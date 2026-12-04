"""
Exercise 069 — Closest Key in a Binary Search Tree                [Tier: ★ Core]
Chapter 45 · Trees · Beginner · Pattern: BST descent (binary search on a tree) · Target time: 10 min

Problem
-------
Given the root of a non-empty binary search tree with distinct integer keys and a target
number (int or float), return the key closest to the target. If two keys are equally
close, return the smaller one. (Resembles "Closest Binary Search Tree Value".)

Examples
--------
Trees are built by inserting keys in the given order (`build_bst`).

>>> solve(build_bst([4, 2, 5, 1, 3]), 3.7)
4
>>> solve(build_bst([4, 2, 5, 1, 3]), 3.5)
3
>>> solve(build_bst([1]), -100)
1

Constraints
-----------
- 1 <= number of nodes <= 10^4
- Keys are distinct integers; the BST property holds.
- The tree may be unbalanced (height up to n).

Hidden edge cases
-----------------
- Target smaller than every key or larger than every key.
- Exact match: answer immediately.
- Ties (target exactly halfway between two keys): the smaller key wins.

Hints
-----
1. At each node the target is either left of it or right of it, so only one subtree can
   contain anything closer than what you have already seen on the path.
2. Track the best key while you walk down; compare with (distance, key) to break ties.

Follow-ups
----------
- k closest keys (inorder + sliding window, or two stacks of predecessors/successors).
- Floor and ceiling of the target (the same descent).
- Inorder successor (see Chapter 14 ex11).

Common wrong answers
--------------------
- Stopping at a leaf and returning it, without remembering better keys seen higher up.
- Ignoring the tie rule (returns the larger key on exact halves).
- Searching both subtrees (correct but O(n)).
"""
from __future__ import annotations


class TreeNode:
    def __init__(self, val: int = 0, left: TreeNode | None = None,
                 right: TreeNode | None = None) -> None:
        self.val = val
        self.left = left
        self.right = right


def build_bst(keys: list[int]) -> TreeNode | None:
    """Insert keys in order (iteratively, so long sorted inputs are fine)."""
    root = None
    for k in keys:
        node = TreeNode(k)
        if root is None:
            root = node
            continue
        cur = root
        while True:
            if k < cur.val:
                if cur.left is None:
                    cur.left = node
                    break
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = node
                    break
                cur = cur.right
    return root


def brute_force(root: TreeNode, target: float) -> int:
    """Inorder to a list, then min by (distance, key)."""
    raise NotImplementedError("TODO")


def solve(root: TreeNode, target: float) -> int:
    """Descend like a search, remembering the best key on the path."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(root, target):
    raise NotImplementedError("TODO")


def main() -> None:
    root = build_bst([4, 2, 5, 1, 3])
    for target in (3.7, 3.5, 4, -100, 100, 1.5, 4.5):
        print(f"keys 1..5, target {target} -> {solve(root, target)}")
    chain = build_bst(list(range(0, 20_000, 2)))
    print(f"sorted-insert chain of 10000 keys, target 7777.3 -> {solve(chain, 7777.3)}")
    print(f"minimal: {minimal(root, 2.5)}")


if __name__ == "__main__":
    main()
