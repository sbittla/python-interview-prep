"""
Exercise 042 — Smallest Letter Greater Than Target (Wrapping)  [Tier: ○ Reference]
Chapter 45 · Binary search · Beginner · Pattern: Upper bound (bisect_right) with wrap-around · Target time: 10 min

Problem
-------
`letters` is a non-empty list of lowercase letters sorted in non-decreasing order (it
may contain repeats). Return the smallest letter in the list that is strictly greater
than `target`. If none is, wrap around and return the first letter.
(Resembles the well-known "Find Smallest Letter Greater Than Target" problem.)

Examples
--------
>>> solve(["c", "f", "j"], "a")
'c'
>>> solve(["c", "f", "j"], "c")
'f'
>>> solve(["c", "f", "j"], "z")
'c'

Constraints
-----------
- 1 <= len(letters) <= 10^4, sorted non-decreasing, lowercase.
- `target` is a lowercase letter (it need not be in the list).

Hidden edge cases
-----------------
- Target equal to a run of duplicates: skip the whole run ("strictly greater").
- Target >= the last letter: wrap to letters[0].
- All letters identical.

Hints
-----
1. "Strictly greater" means the first index whose letter is > target: an upper bound.
2. If that index equals len(letters), wrap with `% len(letters)`.

Approach ladder
---------------
1. Brute force — scan left to right for the first letter > target. O(n) time.
2. Optimal — upper-bound binary search (or `bisect.bisect_right`), then wrap. O(log n)
   time, O(1) space.

Complexity
----------
Optimal: O(log n) time, O(1) space.

Follow-ups
----------
- Largest letter strictly smaller than target, wrapping to the last letter.
- Many queries: since the alphabet is 26 letters, precompute all 26 answers once.

Common wrong answers
--------------------
- Using bisect_left: returns the target itself when present.
- Forgetting the wrap and indexing past the end.
- Comparing with >= in a hand-written loop (same bug as bisect_left).
"""
from __future__ import annotations

from bisect import bisect_right


def brute_force(letters: list[str], target: str) -> str:
    for ch in letters:
        if ch > target:
            return ch
    return letters[0]


def solve(letters: list[str], target: str) -> str:
    """Hand-written upper bound, then wrap."""
    lo, hi = 0, len(letters)
    while lo < hi:
        mid = (lo + hi) // 2
        if letters[mid] <= target:
            lo = mid + 1
        else:
            hi = mid
    return letters[lo % len(letters)]


# Minimal interview version
def minimal(letters, target):
    return letters[bisect_right(letters, target) % len(letters)]


def main() -> None:
    for letters, target in ((["c", "f", "j"], "a"), (["c", "f", "j"], "c"), (["c", "f", "j"], "d"),
                            (["c", "f", "j"], "j"), (["c", "f", "j"], "z"), (["e", "e", "e", "n", "n"], "e"),
                            (["x", "x"], "x")):
        print(f"next after {target!r} in {''.join(letters)}: {solve(letters, target)!r}")
    letters = list("aabdffkmmqz")
    print(f"brute force agrees: {all(brute_force(letters, t) == solve(letters, t) for t in 'abcdefghijklmnopqrstuvwxyz')}")
    print(f"minimal version: {minimal(letters, 'm')!r}")


if __name__ == "__main__":
    main()
