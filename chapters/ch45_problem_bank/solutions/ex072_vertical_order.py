"""
Exercise 072 — Read a Tree Column by Column                [Tier: ◆ Extended]
Chapter 45 · Trees · Intermediate · Pattern: BFS with coordinates · Target time: 20 min

Problem
-------
Place the root at column 0; a left child sits one column to the left of its parent and a
right child one column to the right. Return the node values grouped by column, from the
leftmost column to the rightmost. Inside a column, list values top to bottom; nodes in the
same row and column are listed left to right (the order a level-order scan meets them).
(Resembles "Binary Tree Vertical Order Traversal".)

Examples
--------
>>> solve(build_tree([3, 9, 20, None, None, 15, 7]))
[[9], [3, 15], [20], [7]]
>>> solve(build_tree([1, 2, 3, 4, 5, 6, 7]))
[[4], [2], [1, 5, 6], [3], [7]]
>>> solve(build_tree([]))
[]

Constraints
-----------
- 0 <= number of nodes <= 10^4
- Values are integers and may repeat.

Hidden edge cases
-----------------
- Two nodes in the same row and column (5 and 6 above): left-to-right order matters.
- A deeper node in a column must come after a shallower one even if DFS reaches it first.
- Skewed trees: all columns on one side of 0 (negative column numbers).

Hints
-----
1. BFS visits nodes top to bottom and, within a row, left to right: exactly the required
   order inside each column.
2. Track the smallest and largest column seen so you can output columns without sorting
   the keys.

Approach ladder
---------------
1. Brute force — DFS recording (column, row, visit order) for every node, then sort all
   records. Preorder meets same-row nodes left to right, so a stable sort by
   (column, row) gives the right answer. O(n log n) time, O(n) space.
2. Optimal — BFS with (node, column) pairs, appending each value to a dict of lists keyed
   by column; read columns from min to max. O(n) time, O(n) space. We move up because BFS
   already produces the order, so no sort is needed.

Complexity
----------
Optimal: O(n) time, O(n) space.

Follow-ups
----------
- The stricter variant: same row and column sorted by value (a sort per cell group is
  then required, O(n log n)).
- Top view / bottom view: the first / last value of each column.
- Sum per column (an array indexed by column - min_column).

Common wrong answers
--------------------
- Plain DFS without a row key: a deep left-subtree node lands above a shallow one.
- Sorting the dict keys every time instead of tracking min and max column.
- Sorting same-row nodes by value when the statement asks for left-to-right order.
"""
from __future__ import annotations

from collections import defaultdict, deque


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


def brute_force(root: TreeNode | None) -> list[list[int]]:
    """Preorder DFS records (col, row, val); stable sort by (col, row)."""
    records = []
    stack = [(root, 0, 0)] if root else []
    while stack:
        node, col, row = stack.pop()
        records.append((col, row, node.val))
        if node.right:
            stack.append((node.right, col + 1, row + 1))
        if node.left:
            stack.append((node.left, col - 1, row + 1))
    records.sort(key=lambda r: (r[0], r[1]))        # stable: keeps preorder within a cell
    out: list[list[int]] = []
    last_col = None
    for col, _, val in records:
        if col != last_col:
            out.append([])
            last_col = col
        out[-1].append(val)
    return out


def solve(root: TreeNode | None) -> list[list[int]]:
    """BFS with columns; output columns from min to max without sorting."""
    if root is None:
        return []
    columns: dict[int, list[int]] = defaultdict(list)
    lo = hi = 0
    queue = deque([(root, 0)])
    while queue:
        node, col = queue.popleft()
        columns[col].append(node.val)
        lo, hi = min(lo, col), max(hi, col)
        if node.left:
            queue.append((node.left, col - 1))
        if node.right:
            queue.append((node.right, col + 1))
    return [columns[c] for c in range(lo, hi + 1)]


# Minimal interview version
def minimal(root):
    cols, q = defaultdict(list), deque([(root, 0)] if root else [])
    while q:
        n, c = q.popleft()
        cols[c].append(n.val)
        q.extend((ch, c + d) for ch, d in ((n.left, -1), (n.right, 1)) if ch)
    return [cols[c] for c in sorted(cols)]


def main() -> None:
    for values in ([3, 9, 20, None, None, 15, 7], [1, 2, 3, 4, 5, 6, 7], [], [1],
                   [1, 2, None, 3, None, 4], [3, 9, 8, 4, 0, 1, 7, None, None, None, 2, 5]):
        print(f"{values} -> {solve(build_tree(values))}")
    print(f"minimal: {minimal(build_tree([1, 2, 3, 4, 5, 6, 7]))}")


if __name__ == "__main__":
    main()
