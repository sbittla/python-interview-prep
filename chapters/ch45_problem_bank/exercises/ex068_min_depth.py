"""
Exercise 068 — Shallowest Leaf of a Binary Tree                [Tier: ★ Core]
Chapter 45 · Trees · Beginner · Pattern: BFS with early exit · Target time: 10 min

Problem
-------
Return the minimum depth of a binary tree: the number of nodes on the shortest path from
the root down to a leaf (a node with no children). An empty tree has depth 0.
(Resembles "Minimum Depth of Binary Tree".)
See also: Chapter 14 ex05 (maximum height) — the min version has a trap.

Examples
--------
>>> solve(build_tree([3, 9, 20, None, None, 15, 7]))
2
>>> solve(build_tree([2, None, 3, None, 4]))
3
>>> solve(build_tree([]))
0

Constraints
-----------
- 0 <= number of nodes <= 10^5
- The tree may be a long chain.

Hidden edge cases
-----------------
- A node with exactly one child is NOT a leaf: for [1, 2] the answer is 2, not 1.
- A chain (every node has one child): the only leaf is at the bottom.
- A huge subtree next to a shallow leaf: BFS should stop early.

Hints
-----
1. Copying the max-depth formula with `min` gives 1 for a root with one child. Why?
2. Visiting the tree level by level, the first leaf you meet is the answer.

Follow-ups
----------
- Return the shallowest leaf's value (leftmost if several).
- Minimum depth of an N-ary tree.
- Shortest path in an unweighted graph is the same BFS (see the Graphs category).

Common wrong answers
--------------------
- `1 + min(depth(left), depth(right))`: counts a one-child node as a leaf.
- DFS that stops at the first leaf it finds (that leaf need not be the shallowest).
- Returning 1 for the empty tree.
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


def brute_force(root: TreeNode | None) -> int:
    """Full DFS; a missing child is not a candidate."""
    raise NotImplementedError("TODO")


def solve(root: TreeNode | None) -> int:
    """BFS; the first leaf seen is the shallowest."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(root):
    raise NotImplementedError("TODO")


def chain(n: int) -> TreeNode:
    root = node = TreeNode(0)
    for i in range(1, n):
        node.right = TreeNode(i)
        node = node.right
    return root


def main() -> None:
    for values in ([3, 9, 20, None, None, 15, 7], [2, None, 3, None, 4], [], [1], [1, 2],
                   [1, 2, 3, 4, 5, None, None, 6]):
        print(f"{values} -> {solve(build_tree(values))}")
    print(f"chain of 100000 nodes -> {solve(chain(100_000))}")
    wide = TreeNode(0, TreeNode(1), chain(50_000))
    print(f"shallow leaf beside a 50000-node chain -> {solve(wide)}")
    print(f"minimal: {minimal(build_tree([3, 9, 20, None, None, 15, 7]))}")


if __name__ == "__main__":
    main()
