"""
Exercise 075 — Flatten a Tree Into a Right-Leaning Chain, In Place                [Tier: ◆ Extended]
Chapter 45 · Trees · Intermediate · Pattern: Rewire using the left subtree's rightmost node · Target time: 20 min

Problem
-------
Rearrange a binary tree in place so that it becomes a chain that follows preorder
(node, left subtree, right subtree): every node's `left` is None and its `right` points to
the next node in preorder. Reuse the existing nodes; return nothing.
(Resembles "Flatten Binary Tree to Linked List".)

Examples
--------
`flattened(values)` builds the tree, calls `solve`, checks every `left` is None, and returns
the values along the `right` chain.

>>> flattened([1, 2, 5, 3, 4, None, 6])
[1, 2, 3, 4, 5, 6]
>>> flattened([])
[]
>>> flattened([0, 1])
[0, 1]

Constraints
-----------
- 0 <= number of nodes <= 10^4; the tree may be a long left chain.
- O(1) extra space for the optimal version.

Hidden edge cases
-----------------
- A pure left chain: every step moves a whole subtree.
- Nodes with only a right child: nothing to splice, just advance.
- Forgetting to clear `left` leaves a tree that is not a chain: nodes become reachable
  twice, once through `left` and once through `right`.

Hints
-----
1. In preorder, the node right after the left subtree ends is the right child. Where
   does the left subtree end? At its rightmost node.
2. At each node with a left child: hang the right subtree off the left subtree's
   rightmost node, move the left subtree to the right, clear left, step right.

Approach ladder
---------------
1. Brute force — collect the nodes in preorder into a list, then relink them in that
   order. O(n) time, O(n) space.
2. Recursive — flatten in reverse preorder (right, left, node) keeping a `prev` pointer:
   node.right = prev, node.left = None. O(n) time, O(h) stack.
3. Optimal — the Morris-style splice loop above. Each edge is walked at most twice
   while finding rightmost nodes: O(n) time, O(1) extra space. We move up to drop both
   the list and the recursion stack.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Flatten into a doubly linked list in inorder order (BST to sorted circular list).
- Flatten so that the chain follows inorder or postorder instead.
- Undo: rebuild the original tree (impossible without extra information — why?).

Common wrong answers
--------------------
- Setting node.right = node.left before saving the old right subtree.
- Not setting node.left = None.
- Using recursion without noticing a 10^4-deep chain exceeds the default recursion limit.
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


def preorder(root: TreeNode | None) -> list[int]:
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node.val)
        stack += [c for c in (node.right, node.left) if c]
    return out


def chain_values(root: TreeNode | None) -> list[int]:
    """Values along `right` pointers; raises if any `left` survived."""
    out = []
    while root:
        if root.left is not None:
            raise ValueError("left pointer not cleared")
        out.append(root.val)
        root = root.right
    return out


def brute_force(root: TreeNode | None) -> None:
    """Collect preorder nodes, relink them."""
    nodes, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        nodes.append(node)
        stack += [c for c in (node.right, node.left) if c]
    for a, b in zip(nodes, nodes[1:] + [None]):
        a.left, a.right = None, b


def solve(root: TreeNode | None) -> None:
    """Splice each left subtree between a node and its right subtree. O(1) space."""
    node = root
    while node:
        if node.left:
            tail = node.left
            while tail.right:               # rightmost node of the left subtree
                tail = tail.right
            tail.right = node.right
            node.right, node.left = node.left, None
        node = node.right


def flattened(values: list[int | None], fn=None) -> list[int]:
    root = build_tree(values)
    (fn or solve)(root)
    return chain_values(root)


# Minimal interview version (reverse preorder with a prev pointer)
def minimal(root):
    prev = None

    def go(n):
        nonlocal prev
        if n:
            go(n.right)
            go(n.left)
            n.right, n.left, prev = prev, None, n
    go(root)


def main() -> None:
    for values in ([1, 2, 5, 3, 4, None, 6], [], [0, 1], [1, None, 2, None, 3], [1, 2, 3, 4, 5, 6, 7]):
        print(f"{values} -> {flattened(values)}")
    root = node = TreeNode(0)
    for i in range(1, 10_000):
        node.left = TreeNode(i)
        node = node.left
    solve(root)
    chain = chain_values(root)
    print(f"left chain of 10000 -> right chain of {len(chain)}, in order: {chain == list(range(10_000))}")
    print(f"minimal: {flattened([1, 2, 5, 3, 4, None, 6], minimal)}")


if __name__ == "__main__":
    main()
