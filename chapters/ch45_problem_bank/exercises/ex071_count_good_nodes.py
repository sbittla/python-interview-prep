"""
Exercise 071 — Count the Nodes No Ancestor Outranks                [Tier: ★ Core]
Chapter 45 · Trees · Intermediate · Pattern: DFS carrying path state downward · Target time: 15 min

Problem
-------
Call a node "good" if no node on the path from the root down to it (excluding itself) has
a strictly larger value. The root is always good. Return the number of good nodes.
(Resembles "Count Good Nodes in Binary Tree".)

Examples
--------
>>> solve(build_tree([3, 1, 4, 3, None, 1, 5]))
4
>>> solve(build_tree([3, 3, None, 4, 2]))
3
>>> solve(build_tree([]))
0

Constraints
-----------
- 0 <= number of nodes <= 10^5
- -10^4 <= value <= 10^4; the tree may be a long chain.

Hidden edge cases
-----------------
- Ties count as good (a 3 below a 3 is good).
- Negative values: start the running maximum at the root's value, not at 0.
- Deep chains: recursion overflows; carry the state on an explicit stack.

Hints
-----
1. A node only needs one number from above: the largest value on its root path.
2. Push (node, max_so_far) pairs on a stack; each child gets max(max_so_far, node.val).

Follow-ups
----------
- Return the good nodes' values in preorder.
- "Visible" nodes when looking down from the root with strictly greater required.
- Maximum difference between a node and any ancestor (carry min and max down).

Common wrong answers
--------------------
- Initialising the running maximum to 0, which makes all-negative trees report 0 or 1.
- Comparing only with the parent instead of the whole path.
- Using `>` where `>=` is needed (ties are good).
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
    """Parent map; walk every node's path up to the root."""
    raise NotImplementedError("TODO")


def solve(root: TreeNode | None) -> int:
    """Iterative DFS carrying the path maximum."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(root):
    raise NotImplementedError("TODO")


def main() -> None:
    for values in ([3, 1, 4, 3, None, 1, 5], [3, 3, None, 4, 2], [], [1], [-5, -6, -4],
                   [2, None, 4, 10, 8, None, None, 4]):
        print(f"{values} -> {solve(build_tree(values))}")
    root = node = TreeNode(0)
    for i in range(1, 100_000):
        node.right = TreeNode(i % 7)
        node = node.right
    print(f"chain of 100000 (values i % 7) -> {solve(root)}")
    print(f"minimal: {minimal(build_tree([3, 1, 4, 3, None, 1, 5]))}")


if __name__ == "__main__":
    main()
