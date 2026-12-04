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

Approach ladder
---------------
1. Brute force — for every cell as top-left corner, grow the square while its new row and
   column are all ones. O((m n) * min(m, n)^2) time, O(1) space.
2. Memoised — recursive side(i, j) with a cache. O(m n) time and space, recursion depth
   up to m + n.
3. Tabulated — fill a (m+1) x (n+1) table row by row. O(m n) time and space.
4. Space-optimised — one row plus the saved diagonal value. O(m n) time, O(n) space. We
   move up because each row reads only the row above.

Complexity
----------
Optimal: O(m n) time, O(n) space.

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
    m = len(grid)
    n = len(grid[0]) if m else 0
    best = 0
    for i in range(m):
        for j in range(n):
            side = 0
            while i + side < m and j + side < n:
                k = side
                if any(grid[i + k][j + c] == 0 for c in range(k + 1)) or any(grid[i + r][j + k] == 0 for r in range(k + 1)):
                    break
                side += 1
            best = max(best, side)
    return best * best


def memoised(grid: list[list[int]]) -> int:
    """side(i, j) recursively with a cache."""
    m = len(grid)
    n = len(grid[0]) if m else 0

    @lru_cache(maxsize=None)
    def side(i: int, j: int) -> int:
        if i < 0 or j < 0 or grid[i][j] == 0:
            return 0
        return 1 + min(side(i - 1, j), side(i, j - 1), side(i - 1, j - 1))

    best = max((side(i, j) for i in range(m) for j in range(n)), default=0)
    return best * best


def tabulated(grid: list[list[int]]) -> int:
    """Full (m+1) x (n+1) table with a zero border."""
    m = len(grid)
    n = len(grid[0]) if m else 0
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    best = 0
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if grid[i - 1][j - 1]:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
                best = max(best, dp[i][j])
    return best * best


def solve(grid: list[list[int]]) -> int:
    """One row plus the remembered diagonal."""
    m = len(grid)
    n = len(grid[0]) if m else 0
    dp = [0] * (n + 1)
    best = 0
    for i in range(m):
        diag = 0  # dp value at (i-1, j-1)
        for j in range(1, n + 1):
            above = dp[j]
            if grid[i][j - 1]:
                dp[j] = 1 + min(above, dp[j - 1], diag)
                if dp[j] > best:
                    best = dp[j]
            else:
                dp[j] = 0
            diag = above
    return best * best


# Minimal interview version
def minimal(grid):
    n = len(grid[0]) if grid else 0
    dp, best = [0] * (n + 1), 0
    for row in grid:
        prev = 0
        for j, v in enumerate(row, 1):
            prev, dp[j] = dp[j], (1 + min(dp[j], dp[j - 1], prev)) if v else 0
            best = max(best, dp[j])
    return best * best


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
