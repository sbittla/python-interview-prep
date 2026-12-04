"""
Exercise 12 — Sudoku solver                        [Tier: ◆ Extended]
Chapter 18 · Pattern: constraint backtracking + MRV (most-constrained cell) · Target time: 35 min

Problem
-------
A 9 x 9 Sudoku grid is given as 9 strings of 9 characters, digits '1'-'9' or '.' for empty.
Fill the empty cells so that every row, column and 3 x 3 box contains the digits 1-9 exactly once.
Return the solved grid (as 9 strings) or None if the puzzle has no solution. Do not modify the
input.

Examples
--------
>>> solve(PUZZLE)[0]
'534678912'

Constraints
-----------
- The input is a 9 x 9 grid; given digits may already conflict (then return None).

Hints
-----
- Same template as N-Queens: slots = empty cells, values = digits, constraints = row/col/box.
- Keep a set of used digits for every row, column and box -> O(1) validity checks.
- Box index of (r, c) is (r // 3) * 3 + c // 3.
- Heuristic: always fill the empty cell with the FEWEST legal digits next ("minimum remaining
  values"). A cell with 0 options means backtrack immediately; a cell with 1 option is forced.

Your task
---------
Implement `brute_force` (reading order, full scans, `node_limit`), `solve` (sets + most-constrained
cell); both record `stats['calls']`.

Follow-ups
----------
- Count solutions and report whether the puzzle is uniquely solvable (stop after two).
- Constraint propagation (naked singles / hidden singles) before searching.
- Exact cover / Dancing Links (Algorithm X) — the production-grade approach.
"""
from __future__ import annotations

PUZZLE = [
    "53..7....",
    "6..195...",
    ".98....6.",
    "8...6...3",
    "4..8.3..1",
    "7...2...6",
    ".6....28.",
    "...419..5",
    "....8..79",
]

HARD = [  # a puzzle with only 17 givens: plain reading-order backtracking struggles here
    "........1",
    ".......23",
    "..4..5...",
    "...1.....",
    "....3.6..",
    "..7...58.",
    "....67...",
    ".1...4...",
    "52.......",
]


def _box(r: int, c: int) -> int:
    return (r // 3) * 3 + c // 3


def brute_force(grid: list[str], stats: dict | None = None,
                node_limit: int | None = None) -> list[str] | None:
    """Reading-order backtracking with full scans. Returns None also when node_limit is hit."""
    raise NotImplementedError("TODO")


def solve(grid: list[str], stats: dict | None = None) -> list[str] | None:
    raise NotImplementedError("TODO")


def is_valid_solution(grid: list[str]) -> bool:
    full = set("123456789")
    return (all(set(row) == full for row in grid)
            and all({grid[r][c] for r in range(9)} == full for c in range(9))
            and all({grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)} == full
                    for br in (0, 3, 6) for bc in (0, 3, 6)))


def _show(grid: list[str]) -> None:
    for r, row in enumerate(grid):
        if r in (3, 6):
            print("    ------+-------+------")
        print("    " + " | ".join(" ".join(row[i:i + 3]) for i in (0, 3, 6)))


def main() -> None:
    print("puzzle:")
    _show(PUZZLE)
    a: dict = {}
    b: dict = {}
    sol_brute = brute_force(PUZZLE, a)
    sol = solve(PUZZLE, b)
    print("solution:")
    _show(sol)
    print("valid:", is_valid_solution(sol), "| same as brute force:", sol == sol_brute)
    print("input untouched:", PUZZLE[0] == "53..7....")
    print("easy puzzle - fewer calls with most-constrained-cell:", b["calls"] < a["calls"])
    h1: dict = {}
    h2: dict = {}
    hard_brute = brute_force(HARD, h1, node_limit=200_000)
    hard = solve(HARD, h2)
    print("hard puzzle (17 givens):")
    print("   reading-order brute force solved within 200,000 calls:", hard_brute is not None)
    print("   MRV solver solved it:", hard is not None and is_valid_solution(hard),
          "| calls under 200,000:", h2["calls"] < 200_000)
    bad = ["55" + PUZZLE[0][2:]] + PUZZLE[1:]
    print("conflicting givens ->", solve(bad))


if __name__ == "__main__":
    main()
