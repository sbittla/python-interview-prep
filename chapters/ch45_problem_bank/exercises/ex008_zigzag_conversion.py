"""
Exercise 008 — Zigzag Row Reading                           [Tier: ○ Reference]
Chapter 45 · Arrays and strings · Intermediate · Pattern: Row simulation / cycle arithmetic · Target time: 15 min

Problem
-------
Write the characters of `s` in a zigzag over `rows` rows: go down row 0, 1, ...,
rows-1, then diagonally back up to row 1, then down again, and so on. Return the
string you get by reading row 0 left to right, then row 1, and so on.
(Resembles the well-known "Zigzag Conversion" problem.)

    rows = 3, s = "PAYPALISHIRING"
    P   A   H   N
    A P L S I I G
    Y   I   R

Examples
--------
>>> solve("PAYPALISHIRING", 3)
'PAHNAPLSIIGYIR'
>>> solve("PAYPALISHIRING", 4)
'PINALSIGYAHRPI'
>>> solve("AB", 1)
'AB'

Constraints
-----------
- 0 <= len(s) <= 1000
- 1 <= rows <= 1000

Hidden edge cases
-----------------
- rows == 1: the direction never flips; a naive "bounce" loop indexes row -1 or 1
  and corrupts the order (or loops forever with a zero step).
- rows >= len(s): the output equals the input.
- Empty string.

Hints
-----
1. You only need to know which row each character lands in; the column is irrelevant.
2. The row pattern repeats with period 2 * (rows - 1).

Follow-ups
----------
- Inverse: given the zigzag reading and rows, recover the original string.
- Return the grid itself as printable lines (pad the gaps with spaces).

Common wrong answers
--------------------
- Not special-casing rows == 1 (cycle length 0, division by zero or infinite loop).
- Flipping direction after moving instead of before, which overshoots to row `rows`.
- Concatenating strings inside the loop instead of joining lists.
"""
from __future__ import annotations


def grid(s: str, rows: int) -> str:
    """Simulate on a full 2-D grid, then read the rows."""
    raise NotImplementedError("TODO")


def row_buckets(s: str, rows: int) -> str:
    raise NotImplementedError("TODO")


def solve(s: str, rows: int) -> str:
    """Index arithmetic per row: period 2*(rows-1)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s, rows):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [("PAYPALISHIRING", 3), ("PAYPALISHIRING", 4), ("AB", 1), ("A", 5), ("", 2),
             ("ABCDE", 2), ("ABCDEFGHIJ", 5)]
    for s, rows in cases:
        print(f"{s!r}, rows={rows} -> {solve(s, rows)!r}")
    ok = all(grid(s, r) == row_buckets(s, r) == solve(s, r) == minimal(s, r) for s, r in cases)
    print(f"grid, buckets and minimal agree: {ok}")


if __name__ == "__main__":
    main()
