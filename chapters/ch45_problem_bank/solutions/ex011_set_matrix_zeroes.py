"""
Exercise 011 — Zero Out Rows and Columns                    [Tier: ★ Core]
Chapter 45 · Arrays and strings · Intermediate · Pattern: In-place markers · Target time: 20 min

Problem
-------
Given an m x n integer matrix, whenever a cell holds 0, set its entire row and column
to 0. Decide what to clear from the ORIGINAL zeros only (zeros you write must not spread
further). Modify the matrix in place and return None. The optimal answer uses O(1)
extra space. (Resembles the well-known "Set Matrix Zeroes" problem.)

Examples
--------
>>> g = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]; solve(g); g
[[1, 0, 1], [0, 0, 0], [1, 0, 1]]
>>> g = [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]; solve(g); g
[[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]

Constraints
-----------
- 1 <= m, n <= 200
- Values are arbitrary integers.

Hidden edge cases
-----------------
- A zero in row 0 or column 0: those are the marker cells, so their own state must be
  saved in two flags BEFORE the markers are written.
- Matrix[0][0] == 0 means both row 0 and column 0 are cleared.
- A 1 x n or m x 1 matrix.
- Clearing on the fly in one pass cascades: new zeros wipe the whole matrix.

Hints
-----
1. You need one bit per row and one bit per column. Where could those bits live
   without allocating anything?
2. Use row 0 and column 0 as the bit storage, but first remember whether row 0 and
   column 0 themselves contained a zero.

Approach ladder
---------------
1. Copy — scan a snapshot of the matrix and zero rows/columns in the original.
   O(mn * (m + n)) time worst case, O(mn) space.
2. Sets — record zero rows and zero columns in two sets, then clear. O(mn) time,
   O(m + n) space.
3. Optimal — store the row/column marks in row 0 and column 0, with two flags for
   the first row and column; clear the interior from the marks, then row 0 and
   column 0 last. O(mn) time, O(1) space. We move up because the matrix itself has
   room for the marks.

Complexity
----------
Optimal: O(m * n) time, O(1) extra space.

Follow-ups
----------
- Sparse matrix stored as a dict of non-zero cells.
- Game of Life: update every cell in place by packing old and new state into spare bits.

Common wrong answers
--------------------
- Zeroing as you discover zeros, so the new zeros trigger more clearing.
- Clearing row 0 / column 0 before reading the markers they store.
- Using a single flag for matrix[0][0] that conflates "row 0 has a zero" with
  "column 0 has a zero".
"""
from __future__ import annotations


def copy_scan(matrix: list[list[int]]) -> None:
    snapshot = [row[:] for row in matrix]
    m, n = len(matrix), len(matrix[0])
    for i in range(m):
        for j in range(n):
            if snapshot[i][j] == 0:
                for c in range(n):
                    matrix[i][c] = 0
                for r in range(m):
                    matrix[r][j] = 0


def with_sets(matrix: list[list[int]]) -> None:
    rows = {i for i, row in enumerate(matrix) for v in row if v == 0}
    cols = {j for row in matrix for j, v in enumerate(row) if v == 0}
    for i, row in enumerate(matrix):
        for j in range(len(row)):
            if i in rows or j in cols:
                row[j] = 0


def solve(matrix: list[list[int]]) -> None:
    """Markers in row 0 and column 0, plus two flags."""
    m, n = len(matrix), len(matrix[0])
    first_row = any(matrix[0][j] == 0 for j in range(n))
    first_col = any(matrix[i][0] == 0 for i in range(m))
    for i in range(1, m):
        for j in range(1, n):
            if matrix[i][j] == 0:
                matrix[i][0] = 0
                matrix[0][j] = 0
    for i in range(1, m):
        for j in range(1, n):
            if matrix[i][0] == 0 or matrix[0][j] == 0:
                matrix[i][j] = 0
    if first_row:
        for j in range(n):
            matrix[0][j] = 0
    if first_col:
        for i in range(m):
            matrix[i][0] = 0


# Minimal interview version (the O(m + n) set version most people write first)
def minimal(matrix):
    zr = {i for i, r in enumerate(matrix) if 0 in r}
    zc = {j for j in range(len(matrix[0])) if any(r[j] == 0 for r in matrix)}
    for i, r in enumerate(matrix):
        for j in range(len(r)):
            if i in zr or j in zc:
                r[j] = 0


def main() -> None:
    cases = [
        [[1, 1, 1], [1, 0, 1], [1, 1, 1]],
        [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]],
        [[1, 2, 3]], [[1], [0], [2]], [[5]], [[1, 0], [1, 1], [0, 1]],
    ]
    for g in cases:
        a = [r[:] for r in g]
        solve(a)
        print(f"{g} -> {a}")
    ok = True
    for g in cases:
        a, b, c, d = ([r[:] for r in g] for _ in range(4))
        solve(a)
        copy_scan(b)
        with_sets(c)
        minimal(d)
        ok &= a == b == c == d
    print(f"copy, sets and minimal agree: {ok}")


if __name__ == "__main__":
    main()
