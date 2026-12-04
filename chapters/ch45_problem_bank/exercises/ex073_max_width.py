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
    raise NotImplementedError("TODO")


def solve(root: TreeNode | None) -> int:
    """BFS over real nodes with per-level normalised heap positions."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(root):
    raise NotImplementedError("TODO")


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
