"""
Exercise 077 — Repair a BST With Two Swapped Keys                [Tier: ◆ Extended]
Chapter 45 · Trees · Advanced · Pattern: Inorder inversions + Morris traversal · Target time: 35 min

Problem
-------
The keys of exactly two nodes of a binary search tree (distinct keys) were swapped by
mistake, so the tree no longer satisfies the BST property. Fix it in place by swapping
those two keys back. Do not change the tree's shape. Return nothing.
(Resembles the well-known "Recover Binary Search Tree" problem.)

Examples
--------
`repaired(values)` builds the tree from a level-order list, calls `solve`, and returns the
repaired tree's level-order list.

>>> repaired([1, 3, None, None, 2])
[3, 1, None, None, 2]
>>> repaired([3, 1, 4, None, None, 2])
[2, 1, 4, None, None, 3]

Constraints
-----------
- 2 <= number of nodes <= 1000
- Exactly two keys are out of place.
- The optimal version uses O(1) extra space (no stack, no recursion).

Hidden edge cases
-----------------
- The swapped keys are adjacent in sorted order: inorder shows ONE inversion.
- They are far apart: TWO inversions; take the first node of the first and the second
  node of the second.
- One of the swapped nodes is the root.

Hints
-----
1. The inorder traversal of a BST is sorted. Swapping two keys creates one or two places
   where a value is larger than the next one.
2. Track the previous node during inorder: on each drop (prev.val > cur.val), the first
   time remember prev as `first` and cur as `second`; on a second drop update `second`.
3. Morris traversal visits inorder in O(1) space by temporarily threading each node's
   inorder predecessor back to it.

Approach ladder
---------------
1. Brute force — read all keys in inorder, sort them, and write them back in inorder.
   O(n log n) time, O(n) space. Fixes the tree but ignores that only two keys moved.
2. Improved — iterative inorder with a stack, detecting the drops on the fly; swap the two
   keys. O(n) time, O(h) space.
3. Optimal — the same detection on top of Morris inorder traversal: O(n) time, O(1) extra
   space; all temporary threads are removed, so the shape is restored. We move up when
   the interviewer asks for constant space (the usual follow-up).

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Validate a BST in O(1) space with the same Morris walk.
- k-th smallest key in O(1) space.
- What if more than two keys were displaced? (Then sorting is the general fix.)

Common wrong answers
--------------------
- Assuming there are always two drops (misses adjacent swaps).
- On the second drop, overwriting `first` as well.
- Leaving Morris threads in place, which corrupts the tree.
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


def to_level(root: TreeNode | None) -> list[int | None]:
    """Tree -> level-order list with None gaps, trailing Nones trimmed."""
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node.val if node else None)
        if node:
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


def _inorder_nodes(root: TreeNode | None) -> list[TreeNode]:
    out, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node)
        node = node.right
    return out


def brute_force(root: TreeNode | None) -> None:
    """Sort the inorder keys and write them back."""
    nodes = _inorder_nodes(root)
    for node, key in zip(nodes, sorted(n.val for n in nodes)):
        node.val = key


def stack_version(root: TreeNode | None) -> None:
    """Inorder with a stack; detect the one or two drops."""
    first = second = prev = None
    for node in _inorder_nodes(root):
        if prev and prev.val > node.val:
            if first is None:
                first = prev
            second = node
        prev = node
    first.val, second.val = second.val, first.val


def solve(root: TreeNode | None) -> None:
    """Morris inorder (O(1) space) with drop detection."""
    first = second = prev = None
    node = root
    while node:
        if node.left is None:
            visit = node
            node = node.right
        else:
            pred = node.left
            while pred.right and pred.right is not node:
                pred = pred.right
            if pred.right is None:          # first arrival: thread and go left
                pred.right = node
                node = node.left
                continue
            pred.right = None               # second arrival: unthread, visit, go right
            visit = node
            node = node.right
        if prev and prev.val > visit.val:
            if first is None:
                first = prev
            second = visit
        prev = visit
    first.val, second.val = second.val, first.val


def repaired(values: list[int | None], fn=None) -> list[int | None]:
    root = build_tree(values)
    (fn or solve)(root)
    return to_level(root)


# Minimal interview version (stack inorder)
def minimal(root):
    st, prev, bad = [], None, []
    while st or root:
        while root:
            st.append(root)
            root = root.left
        root = st.pop()
        if prev and prev.val > root.val:
            bad += [prev, root]
        prev, root = root, root.right
    a, b = bad[0], bad[-1]
    a.val, b.val = b.val, a.val


def main() -> None:
    for values in ([1, 3, None, None, 2], [3, 1, 4, None, None, 2], [1, 2], [2, None, 1],
                   [4, 2, 6, 1, 7, 5, 3]):
        print(f"{values} -> {repaired(values)}")
    print(f"minimal: {repaired([3, 1, 4, None, None, 2], minimal)}")


if __name__ == "__main__":
    main()
