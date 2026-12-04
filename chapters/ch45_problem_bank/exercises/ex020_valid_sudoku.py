"""
Exercise 020 — Validate a Partial Sudoku Board              [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Intermediate · Pattern: Composite keys in one seen-set · Target time: 15 min

Problem
-------
A 9 x 9 board is given as 9 strings of 9 characters; digits '1'-'9' are filled cells
and '.' is empty. Return True if no digit repeats within any row, any column, or any of
the nine 3 x 3 boxes. Only the filled cells are checked — the board need not be
solvable. Also write `first_conflict(board)` that returns the first offending cell
(row, col) in row-major order whose digit already appeared in its row, column or box,
or None. (Resembles the well-known "Valid Sudoku" problem.)
See also: Chapter 18 ex12 (solving a Sudoku with backtracking).

Examples
--------
>>> solve(EXAMPLE_VALID)
True
>>> solve(EXAMPLE_INVALID)
False
>>> first_conflict(EXAMPLE_INVALID)
(3, 0)

Constraints
-----------
- Exactly 9 strings of length 9, characters in '1'-'9' or '.'.

Hidden edge cases
-----------------
- An empty board ('.' everywhere) is valid.
- A duplicate only within a box (different rows and columns) — easy to miss if you
  check rows and columns only.
- Box index: (r // 3) * 3 + c // 3. Using r // 3 + c // 3 merges boxes (0, 1) and (1, 0).
- A board that is valid but unsolvable is still valid here.

Hints
-----
1. Every filled cell belongs to exactly three groups: its row, its column, its box.
2. Put tagged keys like ("r", row, digit) into ONE set; a repeat key is a conflict.

Follow-ups
----------
- Generalise to N^2 x N^2 boards with N x N boxes.
- Check the board after each move in O(1) (keep the three count tables live).
- Validate a COMPLETE solution (every group must be exactly {1..9}).

Common wrong answers
--------------------
- Wrong box index formula (see hidden edge cases).
- Treating '.' as a value and reporting duplicates of '.'.
- Using one set per digit instead of per group, which flags legal repeats in different rows.
"""
from __future__ import annotations

EXAMPLE_VALID = [
    "53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1",
    "7...2...6", ".6....28.", "...419..5", "....8..79",
]
EXAMPLE_INVALID = ["5" + row[1:] if i == 3 else row for i, row in enumerate(EXAMPLE_VALID)]


def three_sweeps(board: list[str]) -> bool:
    raise NotImplementedError("TODO")


def first_conflict(board: list[str]) -> tuple[int, int] | None:
    raise NotImplementedError("TODO")


def solve(board: list[str]) -> bool:
    """One pass; each filled cell adds three tagged keys to one set."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(board):
    raise NotImplementedError("TODO")


def main() -> None:
    empty = ["." * 9] * 9
    box_only = ["1........", "..1......"] + ["." * 9] * 7
    for name, board in [("valid example", EXAMPLE_VALID), ("invalid example", EXAMPLE_INVALID),
                        ("empty", empty), ("box-only duplicate", box_only)]:
        print(f"{name}: valid={solve(board)}, first conflict={first_conflict(board)}")
    boards = [EXAMPLE_VALID, EXAMPLE_INVALID, empty, box_only]
    print(f"three sweeps agree: {all(three_sweeps(b) == solve(b) for b in boards)}")
    print(f"minimal agrees: {all(minimal(b) == solve(b) for b in boards)}")


if __name__ == "__main__":
    main()
