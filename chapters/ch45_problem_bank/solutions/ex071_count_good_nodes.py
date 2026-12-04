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

Approach ladder
---------------
1. Brute force — record each node's parent, then for every node walk up to the root and
   compare. O(n * h) time (O(n^2) on a chain), O(n) space.
2. Optimal — one DFS (or BFS) that carries the running maximum down the tree.
   O(n) time, O(h) space. We move up because the path maximum can be passed down
   instead of recomputed for every node.

Complexity
----------
Optimal: O(n) time, O(h) extra space (O(n) worst case on a chain).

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
    if root is None:
        return 0
    parent: dict[TreeNode, TreeNode | None] = {root: None}
    stack = [root]
    while stack:
        node = stack.pop()
        for c in (node.left, node.right):
            if c:
                parent[c] = node
                stack.append(c)
    good = 0
    for node in parent:
        anc = parent[node]
        while anc is not None and anc.val <= node.val:
            anc = parent[anc]
        good += anc is None
    return good


def solve(root: TreeNode | None) -> int:
    """Iterative DFS carrying the path maximum."""
    if root is None:
        return 0
    good = 0
    stack = [(root, root.val)]
    while stack:
        node, best = stack.pop()
        if node.val >= best:
            good += 1
        best = max(best, node.val)
        for c in (node.left, node.right):
            if c:
                stack.append((c, best))
    return good


# Minimal interview version
def minimal(root):
    def dfs(n, hi):
        if not n:
            return 0
        hi2 = max(hi, n.val)
        return (n.val >= hi) + dfs(n.left, hi2) + dfs(n.right, hi2)
    return dfs(root, float("-inf"))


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
