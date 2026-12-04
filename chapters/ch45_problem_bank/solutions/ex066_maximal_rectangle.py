"""
Exercise 066 — Largest All-Ones Rectangle in a Binary Grid                [Tier: ◆ Extended]
Chapter 45 · Stacks and queues · Advanced · Pattern: Reduce to histogram + monotonic stack · Target time: 35 min

Problem
-------
A grid is given as a list of equal-length strings of '0' and '1'. Return the area of the
largest axis-aligned rectangle that contains only '1' cells.
(Resembles the well-known "Maximal Rectangle" problem.)
See also: Chapter 12 ex07 (largest rectangle in a histogram) — this problem reuses it.

Examples
--------
>>> solve(["10100", "10111", "11111", "10010"])
6
>>> solve(["0"])
0
>>> solve(["111", "111"])
6

Constraints
-----------
- 0 <= rows, cols <= 200
- Every row has the same length; cells are '0' or '1'.

Hidden edge cases
-----------------
- Empty grid ([]) or rows of length 0 ([""]).
- A single row or a single column (the histogram has one bar or bars of height 1).
- The best rectangle is a full column, not the widest strip.

Hints
-----
1. Fix the bottom row of the rectangle. For each column, how many consecutive '1's end
   at that row? Those counts are bar heights of a histogram.
2. The largest rectangle with that bottom row is the largest rectangle in the histogram.
   Update heights row by row (reset to 0 on a '0').

Approach ladder
---------------
1. Brute force — for every top-left cell, extend down row by row while tracking the
   narrowest run of '1's to the right. O(R^2 * C) after precomputing run lengths
   (O(R^2 * C^2) without). At 200 x 200 that is 8 * 10^6 inner steps: slow in Python.
2. Optimal — per row, update the histogram heights in O(C) and run the monotonic-stack
   "largest rectangle in histogram" in O(C). O(R * C) time, O(C) space. We move up
   because the stack finds, for every bar, its widest span at once instead of trying
   every top row.

Complexity
----------
Optimal: O(R * C) time, O(C) extra space.

Follow-ups
----------
- Largest all-ones square instead (simple DP: min of three neighbours + 1).
- Count all all-ones submatrices (stack with running sums).
- Return the rectangle's corners, not just its area.

Common wrong answers
--------------------
- Not resetting a column's height to 0 when the cell is '0'.
- Forgetting to flush the histogram stack at the end of the row (sentinel bar of 0).
- Taking the largest all-ones square instead of rectangle.
"""
from __future__ import annotations


def brute_force(grid: list[str]) -> int:
    """Every top-left corner; grow downward tracking the narrowest run of 1s."""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    run = [[0] * (cols + 1) for _ in range(rows)]   # run[r][c]: 1s starting at (r, c) going right
    for r in range(rows):
        for c in range(cols - 1, -1, -1):
            run[r][c] = run[r][c + 1] + 1 if grid[r][c] == "1" else 0
    best = 0
    for top in range(rows):
        for c in range(cols):
            width = cols
            for bottom in range(top, rows):
                width = min(width, run[bottom][c])
                if width == 0:
                    break
                best = max(best, width * (bottom - top + 1))
    return best


def largest_in_histogram(heights: list[int]) -> int:
    """Monotonic increasing stack; a sentinel 0 flushes it."""
    best = 0
    stack: list[int] = []
    for i, h in enumerate([*heights, 0]):
        while stack and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            left = stack[-1] + 1 if stack else 0
            best = max(best, height * (i - left))
        stack.append(i)
    return best


def solve(grid: list[str]) -> int:
    """Row-by-row histogram heights + largest rectangle in histogram."""
    if not grid:
        return 0
    heights = [0] * len(grid[0])
    best = 0
    for row in grid:
        for c, cell in enumerate(row):
            heights[c] = heights[c] + 1 if cell == "1" else 0
        best = max(best, largest_in_histogram(heights))
    return best


# Minimal interview version
def minimal(grid):
    if not grid:
        return 0
    h, best = [0] * (len(grid[0]) + 1), 0          # trailing 0 is the sentinel bar
    for row in grid:
        for c, x in enumerate(row):
            h[c] = h[c] + 1 if x == "1" else 0
        st = [-1]
        for i, v in enumerate(h):
            while st[-1] != -1 and h[st[-1]] >= v:
                top = h[st.pop()]
                best = max(best, top * (i - st[-1] - 1))
            st.append(i)
    return best


def main() -> None:
    grids = [
        ["10100", "10111", "11111", "10010"],
        ["0"],
        ["111", "111"],
        [],
        [""],
        ["1", "1", "1", "0", "1"],
        ["0110", "0110", "1111"],
    ]
    for g in grids:
        print(f"{g} -> {solve(g)}")
    print(f"histogram [2, 1, 5, 6, 2, 3] -> {largest_in_histogram([2, 1, 5, 6, 2, 3])}")
    big = ["".join("0" if (r * c) % 17 == 5 else "1" for c in range(200)) for r in range(200)]
    print(f"200x200 grid -> {solve(big)} (brute agrees: {brute_force(big[:40]) == solve(big[:40])})")
    print(f"minimal: {minimal(['10100', '10111', '11111', '10010'])}")


if __name__ == "__main__":
    main()
