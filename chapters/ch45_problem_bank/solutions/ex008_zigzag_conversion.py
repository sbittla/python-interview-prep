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

Approach ladder
---------------
1. Grid — build a rows x n character grid, place characters by walking down/diagonal,
   then read row by row skipping blanks. O(rows * n) time and space.
2. Row buckets — keep one list per row and a direction flag that flips at row 0 and
   row rows-1. O(n) time and space. We move up because the blanks were wasted work.
3. Arithmetic — for row r, the characters are at indices k*cycle + r and (for middle
   rows) k*cycle + cycle - r. O(n) time, O(n) output, no simulation.

Complexity
----------
Row buckets / arithmetic: O(n) time, O(n) space for the output.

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
    if rows == 1 or rows >= len(s):
        return s
    cols = len(s)  # generous upper bound on columns
    board = [[""] * cols for _ in range(rows)]
    r = c = 0
    going_down = True
    for ch in s:
        board[r][c] = ch
        if going_down:
            if r == rows - 1:
                going_down = False
                r, c = r - 1, c + 1
            else:
                r += 1
        else:
            if r == 0:
                going_down = True
                r += 1
            else:
                r, c = r - 1, c + 1
    return "".join("".join(row) for row in board)


def row_buckets(s: str, rows: int) -> str:
    if rows == 1 or rows >= len(s):
        return s
    buckets: list[list[str]] = [[] for _ in range(rows)]
    r, step = 0, 1
    for ch in s:
        buckets[r].append(ch)
        if r == 0:
            step = 1
        elif r == rows - 1:
            step = -1
        r += step
    return "".join("".join(b) for b in buckets)


def solve(s: str, rows: int) -> str:
    """Index arithmetic per row: period 2*(rows-1)."""
    n = len(s)
    if rows == 1 or rows >= n:
        return s
    cycle = 2 * (rows - 1)
    out: list[str] = []
    for r in range(rows):
        for k in range(r, n, cycle):
            out.append(s[k])
            diag = k + cycle - 2 * r
            if 0 < r < rows - 1 and diag < n:
                out.append(s[diag])
    return "".join(out)


# Minimal interview version
def minimal(s, rows):
    if rows == 1:
        return s
    out, r, step = [""] * rows, 0, 1
    for ch in s:
        out[r] += ch
        if r in (0, rows - 1):
            step = 1 if r == 0 else -1
        r += step
    return "".join(out)


def main() -> None:
    cases = [("PAYPALISHIRING", 3), ("PAYPALISHIRING", 4), ("AB", 1), ("A", 5), ("", 2),
             ("ABCDE", 2), ("ABCDEFGHIJ", 5)]
    for s, rows in cases:
        print(f"{s!r}, rows={rows} -> {solve(s, rows)!r}")
    ok = all(grid(s, r) == row_buckets(s, r) == solve(s, r) == minimal(s, r) for s, r in cases)
    print(f"grid, buckets and minimal agree: {ok}")


if __name__ == "__main__":
    main()
