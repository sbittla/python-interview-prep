"""
Exercise 111 — Largest All-Ones Square in a Grid               [Tier: ★ Core]
Chapter 45 · Dynamic programming · Intermediate · Pattern: 2D DP "min of three neighbours" with a rolling row · Target time: 25 min

Problem
-------
Given a rectangular grid of 0s and 1s, return the area of the largest square sub-grid
made only of 1s. (Resembles the well-known "Maximal Square" problem.) See also:
Chapter 19 ex03 (grid paths) — the same row-by-row fill, but the cell meaning is "size of
the best square ending here".

Examples
--------
>>> solve([[1, 0, 1, 0, 0], [1, 0, 1, 1, 1], [1, 1, 1, 1, 1], [1, 0, 0, 1, 0]])
4
>>> solve([[0, 1], [1, 0]])
1
>>> solve([[0]])
0

Constraints
-----------
- 0 <= rows, cols <= 300; every cell is 0 or 1.

Hidden edge cases
-----------------
- Empty grid ([] or [[]]): area 0.
- All zeros: 0; a single 1 anywhere: 1.
- Return the area (side squared), not the side.
- Long thin grids (1 x 300) can never exceed area 1.

Hints
-----
1. Let side(i, j) be the side of the largest all-ones square whose bottom-right corner is (i, j).
2. If grid[i][j] is 1, side(i, j) = 1 + min(side above, side left, side diagonal).
3. Only the previous row (and the cell to the left) is needed.

Follow-ups
----------
- Count all all-ones squares (sum of side(i, j) over the grid).
- Largest all-ones rectangle (histogram + monotonic stack per row).
- Grid given as strings of '0'/'1' characters — convert or compare to '1'.

Common wrong answers
--------------------
- Returning the side instead of the area.
- Using max of the three neighbours instead of min.
- In the 1D version, overwriting dp[j-1] before it is read as the diagonal.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(grid: list[list[int]]) -> int:
    """Grow a square from every top-left corner."""
    raise NotImplementedError("TODO")


def memoised(grid: list[list[int]]) -> int:
    """side(i, j) recursively with a cache."""
    raise NotImplementedError("TODO")


def tabulated(grid: list[list[int]]) -> int:
    """Full (m+1) x (n+1) table with a zero border."""
    raise NotImplementedError("TODO")


def solve(grid: list[list[int]]) -> int:
    """One row plus the remembered diagonal."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(grid):
    raise NotImplementedError("TODO")


def main() -> None:
    example = [[1, 0, 1, 0, 0], [1, 0, 1, 1, 1], [1, 1, 1, 1, 1], [1, 0, 0, 1, 0]]
    cases = {
        "example": example,
        "diagonal 1s": [[0, 1], [1, 0]],
        "single 0": [[0]],
        "empty": [],
        "empty row": [[]],
        "1 x 6 ones": [[1] * 6],
        "all ones 5x7": [[1] * 7 for _ in range(5)],
    }
    for name, grid in cases.items():
        print(f"{name:13} -> area {solve(grid)}")
    big = [[0 if (i * 7 + j * 3) % 29 == 0 else 1 for j in range(300)] for i in range(300)]
    print(f"300x300 patterned grid -> area {solve(big)}")
    print(f"all rungs agree on the small cases: "
          f"{all(brute_force(g) == memoised(g) == tabulated(g) == minimal(g) == solve(g) for g in cases.values())}")


if __name__ == "__main__":
    main()
