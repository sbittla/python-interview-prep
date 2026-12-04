"""
Exercise 076 — Fewest Cameras to Watch Every Node                [Tier: ◆ Extended]
Chapter 45 · Trees · Advanced · Pattern: Postorder greedy with node states (tree DP) · Target time: 35 min

Problem
-------
You may install cameras on nodes of a binary tree. A camera watches its own node, its
parent and its children. Return the minimum number of cameras needed so that every node
is watched. (Resembles the well-known "Binary Tree Cameras" problem.)
See also: Chapter 19 ex10 (house robber on a tree), whose follow-up mentions this problem.

Examples
--------
>>> solve(build_tree([0, 0, None, 0, 0]))
1
>>> solve(build_tree([0, 0, None, 0, None, 0, None, None, 0]))
2
>>> solve(build_tree([0]))
1

Constraints
-----------
- 1 <= number of nodes <= 1000 (the iterative solution handles 10^5).
- Node values are irrelevant.

Hidden edge cases
-----------------
- A single node needs one camera.
- The root may end up unwatched after the bottom-up pass and need its own camera.
- Long chains: answer is ceil(n / 3) — a quick sanity check.

Hints
-----
1. Leaves are the worst places for cameras: a camera on a leaf's parent covers the leaf,
   the parent and the grandparent.
2. Work bottom-up and give each node one of three states: NEEDS (not watched yet),
   HAS_CAMERA, WATCHED (covered by a child, no camera). A missing child counts as
   WATCHED.
3. If any child NEEDS, this node must hold a camera. Else, if any child HAS_CAMERA, this
   node is WATCHED. Else it NEEDS — leave it for its parent.

Approach ladder
---------------
1. Brute force — try camera sets in order of size and test coverage. O(2^n * n): only for
   tiny trees, but an unarguable test oracle.
2. Tree DP — for every node compute three costs: (a) camera here, (b) no camera but
   watched by a child, (c) no camera, not watched yet but everything below is. Combine
   children in O(1). O(n) time, O(h) space. Correct and systematic.
3. Optimal — the greedy postorder above, which is what the DP collapses to. O(n) time,
   O(h) space (iterative postorder here, so deep chains are fine). We move up because the
   greedy has three integer states instead of three cost tables and is easier to explain.

Complexity
----------
Optimal: O(n) time, O(n) extra for the iterative postorder bookkeeping (O(h) recursively).

Follow-ups
----------
- Return the set of nodes that get cameras.
- Cameras cost different amounts per node: the greedy fails; use the DP.
- Cameras that watch distance <= 2: more states.

Common wrong answers
--------------------
- Putting cameras on all leaves' parents but forgetting the root check at the end.
- Treating a missing child as NEEDS (which forces cameras on every leaf).
- Placing cameras top-down greedily from the root (not optimal).
- Writing `return cams + (go(root) == 0)` with a nonlocal counter: Python evaluates
  `cams` (still 0) before `go` runs.
"""
from __future__ import annotations

from collections import deque
from itertools import combinations

NEEDS, HAS_CAMERA, WATCHED = 0, 1, 2
INF = float("inf")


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


def _postorder(root: TreeNode) -> list[TreeNode]:
    """Nodes in an order where children come before parents."""
    order, stack = [], [root]
    while stack:
        node = stack.pop()
        order.append(node)
        stack += [c for c in (node.left, node.right) if c]
    return order[::-1]


def brute_force(root: TreeNode) -> int:
    """Smallest camera set that covers everything (exponential)."""
    nodes = _postorder(root)
    neighbours = {n: {n} | {c for c in (n.left, n.right) if c} for n in nodes}
    for n in nodes:
        for c in (n.left, n.right):
            if c:
                neighbours[c].add(n)
    for size in range(1, len(nodes) + 1):
        for cams in combinations(nodes, size):
            covered = set().union(*(neighbours[c] for c in cams))
            if len(covered) == len(nodes):
                return size
    raise AssertionError("unreachable")


def tree_dp(root: TreeNode) -> int:
    """Three costs per node: camera here / watched by a child / unwatched (below all fine)."""
    cost = {None: (INF, 0, 0)}   # missing child: no camera possible, counts as watched
    for n in _postorder(root):
        (lc, lw, lu), (rc, rw, ru) = cost[n.left], cost[n.right]
        cam = 1 + min(lc, lw, lu) + min(rc, rw, ru)
        watched = min(lc + min(rc, rw), rc + min(lc, lw))
        unwatched = lw + rw
        cost[n] = (cam, watched, unwatched)
    c, w, _ = cost[root]
    return min(c, w)


def solve(root: TreeNode) -> int:
    """Greedy postorder with three states."""
    state: dict[TreeNode | None, int] = {None: WATCHED}
    cameras = 0
    for n in _postorder(root):
        kids = (state[n.left], state[n.right])
        if NEEDS in kids:
            state[n] = HAS_CAMERA
            cameras += 1
        elif HAS_CAMERA in kids:
            state[n] = WATCHED
        else:
            state[n] = NEEDS
    return cameras + (state[root] == NEEDS)


# Minimal interview version
def minimal(root):
    cams = 0

    def go(n):                      # 0 needs, 1 camera, 2 watched
        nonlocal cams
        if not n:
            return 2
        a, b = go(n.left), go(n.right)
        if a == 0 or b == 0:
            cams += 1
            return 1
        return 2 if a == 1 or b == 1 else 0
    top = go(root)                  # run first: `cams + (go(root) == 0)` reads cams too early
    return cams + (top == 0)


def chain(n: int) -> TreeNode:
    root = node = TreeNode(0)
    for _ in range(n - 1):
        node.left = TreeNode(0)
        node = node.left
    return root


def main() -> None:
    for values in ([0, 0, None, 0, 0], [0, 0, None, 0, None, 0, None, None, 0], [0],
                   [0, 0, 0], [0, 0, 0, 0, 0, 0, 0]):
        root = build_tree(values)
        print(f"{values} -> {solve(root)} (dp {tree_dp(root)})")
    for n in (1, 2, 3, 4, 7, 100_000):
        print(f"chain of {n} -> {solve(chain(n))} (ceil(n/3) = {-(-n // 3)})")
    print(f"minimal: {minimal(build_tree([0, 0, None, 0, None, 0, None, None, 0]))}")


if __name__ == "__main__":
    main()
