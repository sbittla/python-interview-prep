"""
Exercise 099 — Words a Keypad Number Could Spell             [Tier: ★ Core]
Chapter 45 · Recursion and backtracking · Beginner · Pattern: Cartesian-product backtracking · Target time: 15 min

Problem
-------
An old phone keypad maps each digit 2-9 to a few letters (2 -> abc, 3 -> def, 4 -> ghi,
5 -> jkl, 6 -> mno, 7 -> pqrs, 8 -> tuv, 9 -> wxyz). Given a string of such digits,
return every letter string the digits could spell, in keypad order (the order you get by
choosing letters left to right, each digit's letters in alphabetical order). An empty
input spells nothing, so return an empty list. (Resembles the well-known "Letter
Combinations of a Phone Number" problem.)

Examples
--------
>>> solve("23")
['ad', 'ae', 'af', 'bd', 'be', 'bf', 'cd', 'ce', 'cf']
>>> solve("7")
['p', 'q', 'r', 's']
>>> solve("")
[]

Constraints
-----------
- 0 <= len(digits) <= 8
- Every character is one of 2-9; anything else raises ValueError.

Hidden edge cases
-----------------
- Empty string returns [], not [""] (a common off-by-one in the base case).
- 7 and 9 carry four letters, so the answer size is 3^a * 4^b, not 3^n.
- A digit 0 or 1 has no letters: reject it rather than silently returning [].

Hints
-----
1. Build the answer one position at a time; at position i, try every letter of digits[i].
2. When the partial string is as long as the input, record it and step back.

Approach ladder
---------------
1. Iterative expansion — start from [""] and, for each digit, extend every partial string
   with every letter. O(n * 4^n) time and O(n * 4^n) space for the intermediate lists.
2. Optimal — backtracking with one shared list as the path: append a letter, recurse, pop.
   Same O(n * 4^n) time (the output itself is that big) but only O(n) extra working
   space beyond the output. We move up because it is the template every harder
   backtracking problem reuses.

Complexity
----------
Optimal: O(n * 4^n) time (output-bound), O(n) recursion depth and path space.

Follow-ups
----------
- Return only combinations that are words in a given dictionary (prune with a trie).
- Generate the combinations lazily (a generator) so a caller can stop early.
- Count the combinations without listing them (product of letter counts).

Common wrong answers
--------------------
- Returning [""] for empty input.
- Mutating the path list and appending it directly to the result (all entries alias it).
- Hard-coding three letters per digit and losing 's' and 'z'.
"""
from __future__ import annotations

from itertools import product

KEYPAD = {
    "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
    "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
}


def _check(digits: str) -> None:
    for d in digits:
        if d not in KEYPAD:
            raise ValueError(f"digit {d!r} has no letters")


def iterative_expansion(digits: str) -> list[str]:
    """Rung 1: grow the list of partial strings one digit at a time."""
    _check(digits)
    if not digits:
        return []
    partial = [""]
    for d in digits:
        partial = [p + ch for p in partial for ch in KEYPAD[d]]
    return partial


def solve(digits: str) -> list[str]:
    """Backtracking with a shared path list."""
    _check(digits)
    if not digits:
        return []
    out: list[str] = []
    path: list[str] = []

    def backtrack(i: int) -> None:
        if i == len(digits):
            out.append("".join(path))
            return
        for ch in KEYPAD[digits[i]]:
            path.append(ch)
            backtrack(i + 1)
            path.pop()

    backtrack(0)
    return out


# Minimal interview version
def minimal(digits):
    if not digits:
        return []
    return ["".join(t) for t in product(*(KEYPAD[d] for d in digits))]


def main() -> None:
    for digits in ("23", "7", "79", ""):
        res = solve(digits)
        shown = res if len(res) <= 9 else res[:4] + ["..."]
        print(f"{digits!r:6} -> {len(res):2} combos {shown}")
    print(f"'2345678' count = {len(solve('2345678'))} (3^6 * 4^1 = {3**6 * 4})")
    try:
        solve("201")
    except ValueError as exc:
        print(f"'201' -> ValueError: {exc}")
    print(f"rungs agree on '2793': {solve('2793') == iterative_expansion('2793') == minimal('2793')}")


if __name__ == "__main__":
    main()
