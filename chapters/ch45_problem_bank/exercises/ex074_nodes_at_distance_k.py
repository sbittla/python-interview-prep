"""
Exercise 074 — Every Node Exactly k Edges Away                [Tier: ★ Core]
Chapter 45 · Trees · Intermediate · Pattern: Tree as an undirected graph (parent map + BFS) · Target time: 20 min

Problem
-------
A binary tree has distinct values. Given the value of a target node and an integer k >= 0,
return the values of all nodes whose distance from the target is exactly k edges, where
paths may go up through parents as well as down. Return them sorted ascending.
(Resembles "All Nodes Distance K in Binary Tree".)

Examples
--------
>>> solve(build_tree([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]), 5, 2)
[1, 4, 7]
>>> solve(build_tree([1]), 1, 3)
[]
>>> solve(build_tree([1, 2, 3]), 2, 0)
[2]

Constraints
-----------
- 1 <= number of nodes <= 10^4; values are distinct.
- The target value is in the tree; 0 <= k <= 10^4.

Hidden edge cases
-----------------
- k = 0: only the target itself.
- Target is the root (only downward paths) or a leaf (mostly upward paths).
- k larger than any distance: empty list.
- Walking up then back down the same edge must not count (no revisits).

Hints
-----
1. Downward is easy. To go upward you need each node's parent: record it in one pass.
2. With parent links, the tree is just an undirected graph: BFS from the target and
   stop at layer k.

Follow-ups
----------
- Minutes for an infection to spread from the target to the whole tree (BFS until empty;
  answer = number of layers - 1).
- Do it without a parent map: recursive "distance to target" returned up the tree.
- Nodes at distance <= k.

Common wrong answers
--------------------
- Searching only the target's subtree (misses nodes reached through the parent).
- BFS without a visited set: bounces back to the node it came from.
- Comparing nodes by value when values are not guaranteed distinct (here they are; say so).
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


def _parents(root: TreeNode) -> dict[TreeNode, TreeNode | None]:
    raise NotImplementedError("TODO")


def brute_force(root: TreeNode, target: int, k: int) -> list[int]:
    """Distance via depths and the lowest common ancestor, for every node."""
    raise NotImplementedError("TODO")


def solve(root: TreeNode, target: int, k: int) -> list[int]:
    """Parent map, then BFS k layers from the target."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(root, target, k):
    raise NotImplementedError("TODO")


def main() -> None:
    tree = build_tree([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    for target, k in ((5, 2), (5, 0), (7, 3), (3, 2), (4, 5), (8, 10)):
        print(f"target={target} k={k} -> {solve(tree, target, k)}")
    print(f"single node, k=3 -> {solve(build_tree([1]), 1, 3)}")
    print(f"minimal: {minimal(tree, 6, 3)}")


if __name__ == "__main__":
    main()
