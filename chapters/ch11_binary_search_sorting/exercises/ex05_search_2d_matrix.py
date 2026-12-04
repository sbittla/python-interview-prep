"""
Exercise 05 — Binary Search on 2D Matrices                         [Tier: ★ Core]
Chapter 11 · Pattern: index mapping / staircase / value-space search · Target time: 20 min

Problem
-------
(a) Each row of an m x n matrix is sorted, and the first value of each row is
greater than the last value of the previous row. Report whether target exists.
(b) Weaker guarantee: every row is sorted left-to-right and every column is
sorted top-to-bottom. Report whether target exists.
(c) ◆ With guarantee (b), return the k-th smallest value (1-based).

Examples
--------
>>> solve([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3)
True
>>> search_staircase([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 10)
False
>>> kth_smallest([[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8)
13

Constraints
-----------
- 0 <= m, n <= 300.

Hints
-----
- (a) One sorted list of length m*n in disguise: index i -> (i // n, i % n).
- (b) Start at the top-right corner: one move makes values smaller, the other bigger.
- (c) Binary search on VALUES in [min, max]; count entries <= x with a staircase
  walk from the bottom-left corner; find the first x whose count >= k.

Wrong-but-tempting
------------------
- Using the virtual-1D search of (a) on a matrix with only guarantee (b):
  [[1, 4], [2, 5]] flattened is [1, 4, 2, 5], which is not sorted, so
  searching for 2 misses it (see wrong_flatten_search).
- Mapping index i to (i // m, i % m) with m = number of ROWS: correct only
  for square matrices. Divide by the number of columns.
- (c) Returning mid instead of lo: mid need not be a matrix value.

Follow-ups
----------
- Why top-right and not top-left? From top-left both moves increase the value,
  so you cannot decide; top-right (or bottom-left) gives one "bigger" and one
  "smaller" direction.
- Count negatives in a row/column-sorted matrix: same staircase, O(m + n).
"""
from __future__ import annotations

import heapq


def brute_force(matrix: list[list[int]], target: int) -> bool:
    raise NotImplementedError("TODO")


def solve(matrix: list[list[int]], target: int) -> bool:
    """Fully sorted (row-major) matrix: virtual 1D binary search."""
    raise NotImplementedError("TODO")


def wrong_flatten_search(matrix: list[list[int]], target: int) -> bool:
    """Wrong-but-tempting: assumes guarantee (a) on a (b)-style matrix."""
    return solve(matrix, target)


def search_staircase(matrix: list[list[int]], target: int) -> bool:
    """Rows and columns sorted: walk from the top-right corner."""
    raise NotImplementedError("TODO")


def count_less_equal(matrix: list[list[int]], x: int) -> int:
    raise NotImplementedError("TODO")


def kth_smallest_heap(matrix: list[list[int]], k: int) -> int:
    raise NotImplementedError("TODO")


def kth_smallest(matrix: list[list[int]], k: int) -> int:
    raise NotImplementedError("TODO")


def main() -> None:
    a = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]
    for t in (3, 13, 60, 1, 0, 61):
        print(f"(a) target={t:>2}: virtual-1D={solve(a, t)} brute={brute_force(a, t)}")
    print("(a) index 6 maps to row/col:", divmod(6, 4), "->", a[6 // 4][6 % 4])
    b = [[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22],
         [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]]
    for t in (5, 20, 30, 18, 0):
        print(f"(b) target={t:>2}: staircase={search_staircase(b, t)} brute={brute_force(b, t)}")
    print("(b) flatten-search(wrong) on [[1,4],[2,5]] for 2:",
          wrong_flatten_search([[1, 4], [2, 5]], 2),
          " staircase:", search_staircase([[1, 4], [2, 5]], 2))
    c = [[1, 5, 9], [10, 11, 13], [12, 13, 15]]
    print("(c) all k:", [kth_smallest(c, k) for k in range(1, 10)])
    print("(c) heap agrees:", [kth_smallest_heap(c, k) for k in range(1, 10)])
    print("empty matrix:", solve([], 1), solve([[]], 1), search_staircase([[]], 1))


if __name__ == "__main__":
    main()
