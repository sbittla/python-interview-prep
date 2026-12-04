"""
Exercise 036 — Longest Same-Letter Block After k Replacements  [Tier: ★ Core]
Chapter 45 · Sliding window · Intermediate · Pattern: Window valid while size - maxfreq <= k · Target time: 25 min

Problem
-------
Given an uppercase string `s` and an integer k >= 0, you may replace at most k
characters with any uppercase letter. Return the length of the longest substring that
can be made of a single repeated letter. (Resembles the well-known "Longest Repeating
Character Replacement" problem.)

Examples
--------
>>> solve("ABAB", 2)
4
>>> solve("AABABBA", 1)
4
>>> solve("ABCD", 0)
1

Constraints
-----------
- 0 <= len(s) <= 10^5, uppercase English letters only
- 0 <= k <= len(s)

Hidden edge cases
-----------------
- Empty string: 0.
- k >= len(s): the whole string.
- k == 0: the longest existing run.
- One letter repeated everywhere.

Hints
-----
1. A window can be made uniform iff (window length) - (count of its most common letter)
   <= k.
2. The answer only improves when the max frequency improves, so a slightly stale max
   frequency never produces a wrong (too large) answer.

Follow-ups
----------
- Return the target letter and window, not just the length.
- Arbitrary Unicode alphabet: the per-letter rung gets slow; the single window still works.

Common wrong answers
--------------------
- Recomputing max(counts) after every shrink and thinking it is required for
  correctness (it is fine, just slower; the stale max is the clever part).
- Using the count of the first letter of the window instead of the most common letter.
- Shrinking with `while` and a stale max: harmless, but explain why `if` suffices.
"""
from __future__ import annotations

from collections import Counter
from string import ascii_uppercase


def brute_force(s: str, k: int) -> int:
    raise NotImplementedError("TODO")


def per_letter(s: str, k: int) -> int:
    """For each letter: longest window with at most k other letters."""
    raise NotImplementedError("TODO")


def solve(s: str, k: int) -> int:
    """Single window; max frequency is allowed to be stale (never decreases)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for s, k in (("ABAB", 2), ("AABABBA", 1), ("ABCD", 0), ("", 2), ("ZZZZ", 0), ("ABBBCCCCAB", 2), ("AB", 5)):
        print(f"{s!r} k={k} -> {solve(s, k)}")
    sample = "BAAACABBBBCAACB"
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"per-letter windows agree: {all(per_letter(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"minimal version: {minimal(sample, 2)}")


if __name__ == "__main__":
    main()
