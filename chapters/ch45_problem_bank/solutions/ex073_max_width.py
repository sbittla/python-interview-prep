"""
Exercise 073 — Widest Level, Counting the Gaps                [Tier: ◆ Extended]
Chapter 45 · Trees · Intermediate · Pattern: BFS with heap-style position indices · Target time: 20 min

Problem
-------
The width of a level is the number of positions between its leftmost and rightmost
existing nodes (inclusive), counting the missing positions in between as if the level
were part of a complete binary tree. Return the largest width over all levels.
(Resembles "Maximum Width of Binary Tree".)

Examples
--------
>>> solve(build_tree([1, 3, 2, 5, 3, None, 9]))
4
>>> solve(build_tree([1, 3, 2, 5, None, None, 9, 6, None, 7]))
7
>>> solve(build_tree([1, 3, None, 5, 3]))
2

Constraints
-----------
- 0 <= number of nodes <= 3000
- The tree may be up to 3000 levels deep.
- Interview versions usually promise the answer fits in 32 bits; Python's ints make that
  guarantee unnecessary here (the demo shows a width of 2^1001).

Hidden edge cases
-----------------
- Empty tree: width 0. Single node: width 1.
- A deep zig-zag: raw heap positions reach 2^depth, enormous numbers (harmless in Python
  but overflow 64-bit ints in other languages).
- Gaps inside a level count; positions beyond the outermost nodes do not.

Hints
-----
1. Number positions like a binary heap: the root is 0, a node at position p has children
   at 2p and 2p + 1. Width of a level = last position - first position + 1.
2. Subtracting the first position of each level from all positions on that level keeps
   the numbers small without changing any width.

Approach ladder
---------------
1. Brute force — BFS keeping explicit None placeholders for every missing position, then
   trim None from both ends of each level. Correct, but a sparse deep tree makes levels
   exponentially long: O(2^h) time and space.
2. Optimal — BFS storing (node, position) only for real nodes, with positions normalised
   per level. O(n) time, O(width) space. We move up because only real nodes are stored.

Complexity
----------
Optimal: O(n) time, O(w) space (w = largest number of real nodes on a level).

Follow-ups
----------
- Return the level number where the maximum is reached.
- The same positions give a quick "is this tree complete?" check (positions 0..n-1).
- Leftmost value on the last level.

Common wrong answers
--------------------
- Counting only the real nodes on a level (ignores the gaps).
- Using 2p + 1 / 2p + 2 for one child and the other scheme for the other side.
- Forgetting the normalisation in languages with fixed-width integers.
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
    """Full levels with None placeholders (exponential on sparse deep trees)."""
    best = 0
    level = [root]
    while any(level):
        first = next(i for i, n in enumerate(level) if n)
        last = max(i for i, n in enumerate(level) if n)
        best = max(best, last - first + 1)
        level = level[first:last + 1]
        level = [c for n in level for c in ((n.left, n.right) if n else (None, None))]
    return best


def solve(root: TreeNode | None) -> int:
    """BFS over real nodes with per-level normalised heap positions."""
    if root is None:
        return 0
    best = 0
    level = [(root, 0)]
    while level:
        best = max(best, level[-1][1] - level[0][1] + 1)
        base = level[0][1]
        nxt = []
        for node, pos in level:
            p = pos - base                      # keep numbers small
            if node.left:
                nxt.append((node.left, 2 * p))
            if node.right:
                nxt.append((node.right, 2 * p + 1))
        level = nxt
    return best


# Minimal interview version
def minimal(root):
    best, lvl = 0, [(root, 0)] if root else []
    while lvl:
        best = max(best, lvl[-1][1] - lvl[0][1] + 1)
        b = lvl[0][1]
        lvl = [(c, 2 * (p - b) + k) for n, p in lvl for k, c in enumerate((n.left, n.right)) if c]
    return best


def zigzag(depth: int) -> TreeNode:
    """Two long chains going outward from the root: width doubles each level."""
    root = TreeNode(0, TreeNode(1), TreeNode(2))
    a, b = root.left, root.right
    for d in range(depth):
        a.left, b.right = TreeNode(d), TreeNode(d)
        a, b = a.left, b.right
    return root


def main() -> None:
    for values in ([1, 3, 2, 5, 3, None, 9], [1, 3, 2, 5, None, None, 9, 6, None, 7],
                   [1, 3, None, 5, 3], [], [1], [1, 2, 3, 4, 5, 6, 7]):
        print(f"{values} -> {solve(build_tree(values))}")
    w = solve(zigzag(1000))
    print(f"two outward chains, depth 1001: width has {len(str(w))} digits, equals 2^1001: {w == 2 ** 1001}")
    print(f"minimal: {minimal(build_tree([1, 3, 2, 5, None, None, 9, 6, None, 7]))}")


if __name__ == "__main__":
    main()
