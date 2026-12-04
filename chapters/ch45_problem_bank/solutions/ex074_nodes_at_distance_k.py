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

Approach ladder
---------------
1. Brute force — compute every node's depth and parent; for each node find its lowest
   common ancestor with the target by walking up, and use
   dist = depth(u) + depth(t) - 2 * depth(lca). O(n * h) time.
2. Optimal — one pass to build a parent map, then BFS from the target over
   left/right/parent edges with a visited set, k layers deep. O(n) time, O(n) space.
   We move up because each node is visited once.

Complexity
----------
Optimal: O(n) time, O(n) space.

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
    parent: dict[TreeNode, TreeNode | None] = {root: None}
    stack = [root]
    while stack:
        node = stack.pop()
        for c in (node.left, node.right):
            if c:
                parent[c] = node
                stack.append(c)
    return parent


def brute_force(root: TreeNode, target: int, k: int) -> list[int]:
    """Distance via depths and the lowest common ancestor, for every node."""
    parent = _parents(root)
    depth = {}
    for node in parent:                     # parent map is filled top-down (DFS order)
        depth[node] = 0 if parent[node] is None else depth[parent[node]] + 1
    t = next(n for n in parent if n.val == target)
    t_ancestors = set()
    a = t
    while a is not None:
        t_ancestors.add(a)
        a = parent[a]
    out = []
    for node in parent:
        lca = node
        while lca not in t_ancestors:
            lca = parent[lca]
        if depth[node] + depth[t] - 2 * depth[lca] == k:
            out.append(node.val)
    return sorted(out)


def solve(root: TreeNode, target: int, k: int) -> list[int]:
    """Parent map, then BFS k layers from the target."""
    parent = _parents(root)
    start = next(n for n in parent if n.val == target)
    seen = {start}
    layer = [start]
    for _ in range(k):
        nxt = []
        for node in layer:
            for nb in (node.left, node.right, parent[node]):
                if nb is not None and nb not in seen:
                    seen.add(nb)
                    nxt.append(nb)
        layer = nxt
        if not layer:
            break
    return sorted(n.val for n in layer)


# Minimal interview version
def minimal(root, target, k):
    par, st = {root: None}, [root]
    while st:
        n = st.pop()
        for c in (n.left, n.right):
            if c:
                par[c] = n
                st.append(c)
    t = next(n for n in par if n.val == target)
    seen, q = {t}, deque([(t, 0)])
    out = []
    while q:
        n, d = q.popleft()
        if d == k:
            out.append(n.val)
            continue
        for nb in (n.left, n.right, par[n]):
            if nb and nb not in seen:
                seen.add(nb)
                q.append((nb, d + 1))
    return sorted(out)


def main() -> None:
    tree = build_tree([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4])
    for target, k in ((5, 2), (5, 0), (7, 3), (3, 2), (4, 5), (8, 10)):
        print(f"target={target} k={k} -> {solve(tree, target, k)}")
    print(f"single node, k=3 -> {solve(build_tree([1]), 1, 3)}")
    print(f"minimal: {minimal(tree, 6, 3)}")


if __name__ == "__main__":
    main()
