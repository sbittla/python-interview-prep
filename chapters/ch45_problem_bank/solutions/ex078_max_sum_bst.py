"""
Exercise 078 — Heaviest Subtree That Is a Valid BST                [Tier: ○ Reference]
Chapter 45 · Trees · Advanced · Pattern: Postorder returning a summary tuple · Target time: 35 min

Problem
-------
In an arbitrary binary tree of integers, consider every node's full subtree (the node and
all its descendants). Among the subtrees that are valid binary search trees (every key in
a left subtree strictly smaller than the node, every key in a right subtree strictly
larger), return the largest sum of keys. The empty subtree is a valid BST with sum 0, so
the answer is never negative. (Resembles "Maximum Sum BST in Binary Tree".)
See also: Chapter 14 ex10 (validate a BST with bounds passed down).

Examples
--------
>>> solve(build_tree([1, 4, 3, 2, 4, 2, 5, None, None, None, None, None, None, 4, 6]))
20
>>> solve(build_tree([4, 3, None, 1, 2]))
2
>>> solve(build_tree([-4, -2, -5]))
0

Constraints
-----------
- 1 <= number of nodes <= 4 * 10^4; the tree may be a long chain.
- -4 * 10^4 <= key <= 4 * 10^4

Hidden edge cases
-----------------
- All keys negative: answer 0 (empty subtree), not the largest negative key.
- A valid BST whose sum is smaller than one of its own BST subtrees (negative keys).
- Duplicate keys break the strict BST property.
- Deep chains: recursion depth 4 * 10^4 needs an iterative postorder.

Hints
-----
1. Whether a subtree is a BST depends only on: are both child subtrees BSTs, and is
   max(left) < node < min(right)?
2. So let every node report (is_bst, min_key, max_key, sum) to its parent. Use +inf / -inf
   for the min / max of an empty subtree so leaves need no special case.

Approach ladder
---------------
1. Brute force — for every node, validate its subtree with the bounds method and, if
   valid, sum it. O(n) per node: O(n^2) time on a chain, O(h) space.
2. Optimal — one postorder pass where each node combines its children's
   (is_bst, lo, hi, total) summaries in O(1). O(n) time, O(n) space for the iterative
   bookkeeping. We move up because each subtree's facts are computed once and reused by
   its parent.

Complexity
----------
Optimal: O(n) time, O(n) space.

Follow-ups
----------
- Largest BST subtree by number of nodes (same summary, count instead of sum).
- Return the root of the best subtree.
- Allow duplicates on one side (<= on the left): adjust the comparison only.

Common wrong answers
--------------------
- Checking only node.left.val < node.val < node.right.val (a grandchild can violate it).
- Initialising the answer with the root's sum or with -infinity instead of 0.
- Stopping the search below a non-BST node (its children can still be BSTs).
"""
from __future__ import annotations

from collections import deque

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


def _all_nodes(root: TreeNode | None) -> list[TreeNode]:
    """Preorder list (parents before children)."""
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node)
        stack += [c for c in (node.right, node.left) if c]
    return out


def brute_force(root: TreeNode | None) -> int:
    """Validate and sum every subtree separately. O(n^2) on a chain."""
    best = 0
    for top in _all_nodes(root):
        ok, total = True, 0
        stack = [(top, -INF, INF)]
        while stack and ok:
            node, lo, hi = stack.pop()
            if not lo < node.val < hi:
                ok = False
                break
            total += node.val
            if node.left:
                stack.append((node.left, lo, node.val))
            if node.right:
                stack.append((node.right, node.val, hi))
        if ok:
            best = max(best, total)
    return best


def solve(root: TreeNode | None) -> int:
    """Postorder; each node combines (is_bst, lo, hi, total) from its children."""
    info: dict[TreeNode | None, tuple[bool, float, float, int]] = {None: (True, INF, -INF, 0)}
    best = 0
    for node in reversed(_all_nodes(root)):          # children before parents
        lb, llo, lhi, lsum = info[node.left]
        rb, rlo, rhi, rsum = info[node.right]
        if lb and rb and lhi < node.val < rlo:
            total = lsum + node.val + rsum
            best = max(best, total)
            info[node] = (True, min(llo, node.val), max(rhi, node.val), total)
        else:
            info[node] = (False, -INF, INF, 0)       # values unused once invalid
    return best


# Minimal interview version (recursive)
def minimal(root):
    best = 0

    def go(n):                       # -> (lo, hi, sum); lo > hi trick marks "not a BST"
        nonlocal best
        if not n:
            return INF, -INF, 0
        l_lo, l_hi, l_s = go(n.left)
        r_lo, r_hi, r_s = go(n.right)
        if l_hi < n.val < r_lo:
            s = l_s + n.val + r_s
            best = max(best, s)
            return min(l_lo, n.val), max(r_hi, n.val), s
        return -INF, INF, 0          # any parent comparison now fails
    go(root)
    return best


def main() -> None:
    cases = [
        [1, 4, 3, 2, 4, 2, 5, None, None, None, None, None, None, 4, 6],
        [4, 3, None, 1, 2],
        [-4, -2, -5],
        [2, 1, 3],
        [5, 4, 8, 3, None, 6, 3],
        [1, None, 10, -5, 20],
        [3, 3, 3],
    ]
    for values in cases:
        print(f"{values} -> {solve(build_tree(values))}")
    root = node = TreeNode(0)
    for i in range(1, 40_000):
        node.right = TreeNode(i)
        node = node.right
    print(f"increasing right chain of 40000 keys -> {solve(root)} (= {sum(range(40_000))})")
    print(f"minimal: {minimal(build_tree(cases[0]))}")


if __name__ == "__main__":
    main()
