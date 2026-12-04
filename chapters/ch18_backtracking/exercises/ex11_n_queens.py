"""
Exercise 11 — N-Queens                             [Tier: ★ Core]
Chapter 18 · Pattern: constraint backtracking (row by row, O(1) conflict sets) · Target time: 25 min

Problem
-------
Place n queens on an n x n chessboard so that no two share a row, a column or a diagonal.
Return every solution as a list of n strings ('Q' for a queen, '.' for empty), solutions in
lexicographic order of their column choices. Also provide `count(n)` returning only how many
solutions exist.

Examples
--------
>>> solve(4)
[['.Q..', '...Q', 'Q...', '..Q.'], ['..Q.', 'Q...', '...Q', '.Q..']]
>>> count(8)
92

Constraints
-----------
- 1 <= n <= 9 for solve; count should handle n = 12 comfortably.

Hints
-----
- Place exactly one queen per row; the decision at row r is "which column?".
- A square (r, c) is attacked if column c, diagonal r - c, or anti-diagonal r + c is taken.
  Keep three sets so each check is O(1).
- For count(), replace the sets with three integers used as bitmasks.

Your task
---------
Implement `brute_force` (column permutations), `solve` (three conflict sets, counts
`stats['calls']`), `count` (bitmasks), `trace`.

Follow-ups
----------
- Return just one solution for large n (there is a constructive O(n) pattern, or use min-conflicts).
- Exploit symmetry: only try columns in the left half of row 0 and double the count.
- N-Queens is the template for any "assign values to slots under constraints" problem (Sudoku,
  graph colouring, scheduling).
"""
from __future__ import annotations

from itertools import permutations


def _render(cols: list[int] | tuple[int, ...]) -> list[str]:
    n = len(cols)
    return ["." * c + "Q" + "." * (n - c - 1) for c in cols]


def brute_force(n: int) -> list[list[str]]:
    raise NotImplementedError("TODO")


def solve(n: int, stats: dict | None = None) -> list[list[str]]:
    raise NotImplementedError("TODO")


def count(n: int) -> int:
    raise NotImplementedError("TODO")


def trace(n: int) -> list[str]:
    """Decision tree of solve(n): one line per tried square, marking dead ends and solutions."""
    raise NotImplementedError("TODO")


def main() -> None:
    sols = solve(4)
    print("n=4 has", len(sols), "solutions:")
    for board in sols:
        for row in board:
            print("   ", row)
        print()
    print("solve(4) == brute_force(4):", sols == brute_force(4))
    print("counts n=1..10:", [count(n) for n in range(1, 11)])
    print("count(12) =", count(12))
    stats: dict = {}
    solve(8, stats)
    print("n=8: brute force tests 40320 permutations; backtracking makes", stats["calls"], "calls")
    print("decision tree for n=4 (first solution branch and its dead ends):")
    lines = trace(4)
    stop = next(i for i, line in enumerate(lines) if "SOLUTION" in line)
    for line in lines[:stop + 1]:
        print("  " + line)


if __name__ == "__main__":
    main()
