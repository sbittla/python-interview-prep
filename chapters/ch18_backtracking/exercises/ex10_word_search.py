"""
Exercise 10 — Word search in a grid                [Tier: ★ Core]
Chapter 18 · Pattern: grid DFS backtracking (mark / unmark) · Target time: 20 min

Problem
-------
Given a grid of letters and a word, decide whether the word can be traced through horizontally or
vertically adjacent cells, using each cell at most once.

Examples
--------
>>> board = [list("ABCE"), list("SFCS"), list("ADEE")]
>>> solve(board, "ABCCED"), solve(board, "SEE"), solve(board, "ABCB")
(True, True, False)

Constraints
-----------
- 1 <= rows, cols <= 6; 1 <= len(word) <= 15; letters only.

Hints
-----
- Start a DFS from every cell that matches word[0].
- Mark the current cell as used (e.g. overwrite it with '#') before exploring neighbours and
  restore it afterwards — that is the choose / unchoose step.
- Cheap pre-checks: the board must contain enough of every letter of the word.

Your task
---------
Implement `brute_force` (copied visited set), `solve` (mark / restore in place + pruning); both
count `stats['calls']`.

Follow-ups
----------
- Find all dictionary words in the grid at once: build a trie (Chapter 17, word search II).
- Return the path, not just True/False.
"""
from __future__ import annotations

from collections import Counter

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def brute_force(board: list[list[str]], word: str, stats: dict | None = None) -> bool:
    raise NotImplementedError("TODO")


def solve(board: list[list[str]], word: str, stats: dict | None = None) -> bool:
    raise NotImplementedError("TODO")


def main() -> None:
    board = [list("ABCE"), list("SFCS"), list("ADEE")]
    for w in ["ABCCED", "SEE", "ABCB", "A", "ESCCBA", "ABCESEEDAS"]:
        print(f"solve(board, {w!r:14}) -> {solve(board, w)}")
    print("board restored after search:", board == [list("ABCE"), list("SFCS"), list("ADEE")])
    # Adversarial case: a sea of A's and a single B that the word ends with.
    grid = [["A"] * 4 for _ in range(4)]
    grid[3][3] = "B"
    word = "A" * 9 + "B"
    a: dict = {}
    b: dict = {}
    r1 = brute_force([row[:] for row in grid], word, a)
    r2 = solve([row[:] for row in grid], word, b)
    print(f"adversarial word {word!r}: brute={r1} solve={r2}")
    print("reversing to start from the rare letter makes fewer calls:", b["calls"] < a["calls"])
    print("missing letter is rejected without any DFS:",
          solve([row[:] for row in grid], "AAC", stats := {}) is False and stats == {})


if __name__ == "__main__":
    main()
