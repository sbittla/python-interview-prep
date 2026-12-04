"""
Exercise 083 — Capture Enclosed Regions                    [Tier: ★ Core]
Chapter 45 · Graphs · Intermediate · Pattern: Border flood fill · Target time: 20 min

Problem
-------
A board is a list of equal-length strings over 'X' (wall) and 'O' (open). A region is a
4-connected group of 'O' cells. A region is enclosed if none of its cells lies on the
board's border. Return a new board in which every enclosed region is turned into 'X';
regions that touch the border stay 'O'. (Resembles the well-known "Surrounded
Regions" problem.)
See also: Chapter 16 ex04 (number of islands) — this twist floods from the border
inward and keeps what it reaches.

Examples
--------
>>> solve(["XXXX", "XOOX", "XXOX", "XOXX"])
['XXXX', 'XXXX', 'XXXX', 'XOXX']
>>> solve(["O"])
['O']
>>> solve([])
[]

Constraints
-----------
- 0 <= rows, cols <= 200
- Every cell is 'X' or 'O'.

Hidden edge cases
-----------------
- Boards with one or two rows/columns: every cell is on the border, nothing changes.
- An 'O' region that touches the border only at a corner cell still escapes.
- A huge serpentine 'O' path connected to the border: recursive DFS overflows.

Hints
-----
1. Deciding "is this region enclosed?" from the inside means exploring the whole
   region first. Can you flip the question?
2. Mark every 'O' reachable from a border 'O'. Everything else that is 'O' is enclosed.

Follow-ups
----------
- Count the enclosed regions instead of flipping them ("closed islands").
- Count enclosed cells ("number of enclaves").
- 8-connectivity: which cells change?

Common wrong answers
--------------------
- Flipping cells during the region scan before knowing whether the region escapes.
- Treating corner border cells as interior.
- Mutating the input strings in place (strings are immutable — build new rows).
"""
from __future__ import annotations

from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def brute_force(board: list[str]) -> list[str]:
    """Explore each region, then flip it if it never touched the border."""
    raise NotImplementedError("TODO")


def solve(board: list[str]) -> list[str]:
    """Flood from border 'O' cells; every unreached 'O' is enclosed."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(board):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        ["XXXX", "XOOX", "XXOX", "XOXX"],
        ["XXXXX", "XOXOX", "XXXXX"],
        ["OOO", "OXO", "OOO"],
        ["XO", "OX"],
        ["O"],
        [],
    ]
    for board in cases:
        print(f"{board} -> {solve(board)}")
    # 199 x 199 serpentine corridor of 'O' starting at the border.
    size = 199
    snake = [["X"] * size for _ in range(size)]
    for r in range(1, size - 1, 2):
        for c in range(1, size - 1):
            snake[r][c] = "O"
        link = size - 2 if (r // 2) % 2 == 0 else 1
        if r + 1 < size - 1:
            snake[r + 1][link] = "O"
    snake[1][0] = "O"
    big = ["".join(row) for row in snake]
    kept = sum(row.count("O") for row in solve(big))
    print(f"serpentine 199x199: open cells kept {kept} of {sum(row.count('O') for row in big)}")
    print(f"brute force agrees: {all(brute_force(b) == solve(b) for b in cases)}")
    print(f"minimal: {minimal(['XXX', 'XOX', 'XXX'])}")


if __name__ == "__main__":
    main()
