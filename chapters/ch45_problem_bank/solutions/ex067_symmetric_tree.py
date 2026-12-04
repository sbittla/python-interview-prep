"""
Exercise 067 — Is the Tree Its Own Mirror Image?                [Tier: ★ Core]
Chapter 45 · Trees · Beginner · Pattern: Paired traversal (two pointers on a tree) · Target time: 10 min

Problem
-------
Return True if a binary tree is symmetric around its centre: the left subtree is a mirror
image of the right subtree in both shape and values.
(Resembles the well-known "Symmetric Tree" problem.)

Examples
--------
Trees are written as level-order lists with None for missing children (`build_tree`).

>>> solve(build_tree([1, 2, 2, 3, 4, 4, 3]))
True
>>> solve(build_tree([1, 2, 2, None, 3, None, 3]))
False
>>> solve(build_tree([]))
True

Constraints
-----------
- 0 <= number of nodes <= 10^5
- Values are integers; the tree may be very deep (a long "V" shape).

Hidden edge cases
-----------------
- Empty tree and single node: symmetric.
- Same values, mirrored shape wrong ([1, 2, 2, None, 3, None, 3]).
- Same shape, values wrong.
- Depth around 5 * 10^4: a recursive answer hits CPython's recursion limit.

Hints
-----
1. Two trees are mirrors when their roots match, A.left mirrors B.right and A.right
   mirrors B.left.
2. Walk two pointers at once: one goes left whenever the other goes right.

Approach ladder
---------------
1. Brute force — BFS level by level, recording children including None placeholders, and
   check that each level reads the same backwards. O(n) time, O(width) space.
2. Recursive pair check — mirror(a, b) on (root.left, root.right). O(n) time, O(h) stack;
   the shortest code, but deep trees overflow the recursion limit.
3. Optimal — the same pair check with an explicit stack of (a, b) pairs. O(n) time,
   O(h) extra space, no recursion limit. We move up for robustness on deep inputs.

Complexity
----------
Optimal: O(n) time, O(h) extra space (h = height).

Follow-ups
----------
- Mirror (invert) the tree in place.
- Are two given trees identical? Mirrors of each other?
- Check symmetry of an N-ary tree (children list must be a mirrored palindrome).

Common wrong answers
--------------------
- Checking only that the inorder traversal is a palindrome: different shapes can share it.
- Comparing left.left with right.left (that tests equality, not mirroring).
- Dropping None placeholders in the level check, so shape differences slip through.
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


def brute_force(root: TreeNode | None) -> bool:
    """Every level (with None placeholders) must be a palindrome."""
    level = [root]
    while any(level):
        vals = [n.val if n else None for n in level]
        if vals != vals[::-1]:
            return False
        level = [child for n in level if n for child in (n.left, n.right)]
    return True


def recursive(root: TreeNode | None) -> bool:
    """Paired recursion (O(h) call stack)."""
    def mirror(a, b):
        if a is None or b is None:
            return a is b
        return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)
    return root is None or mirror(root.left, root.right)


def solve(root: TreeNode | None) -> bool:
    """Paired traversal with an explicit stack."""
    if root is None:
        return True
    stack = [(root.left, root.right)]
    while stack:
        a, b = stack.pop()
        if a is None and b is None:
            continue
        if a is None or b is None or a.val != b.val:
            return False
        stack.append((a.left, b.right))
        stack.append((a.right, b.left))
    return True


# Minimal interview version
def minimal(root):
    st = [(root, root)]
    while st:
        a, b = st.pop()
        if a and b and a.val == b.val:
            st += [(a.left, b.right), (a.right, b.left)]
        elif a or b:
            return False
    return True


def deep_v(depth: int) -> TreeNode:
    """A symmetric 'V': two mirrored chains of the given depth."""
    root = TreeNode(0)
    a = root.left = TreeNode(1)
    b = root.right = TreeNode(1)
    for d in range(2, depth + 1):
        a.left = TreeNode(d)
        b.right = TreeNode(d)
        a, b = a.left, b.right
    return root


def main() -> None:
    for values in ([1, 2, 2, 3, 4, 4, 3], [1, 2, 2, None, 3, None, 3], [], [7],
                   [1, 2, 2, 3, None, None, 3], [1, 2, 3]):
        print(f"{values} -> {solve(build_tree(values))}")
    print(f"deep V (50000 per side) -> {solve(deep_v(50_000))}")
    print(f"minimal: {minimal(build_tree([1, 2, 2, 3, 4, 4, 3]))}")


if __name__ == "__main__":
    main()
