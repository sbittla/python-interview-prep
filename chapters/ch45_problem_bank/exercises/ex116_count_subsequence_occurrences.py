"""
Exercise 116 — Count the Ways a Word Hides in a Text          [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Advanced · Pattern: Two-sequence counting DP, reverse 1D update · Target time: 30 min

Problem
-------
Given a text s and a word t, count how many different sets of positions in s spell t
when read left to right (that is, how many times t occurs as a subsequence of s). Two
occurrences differ if they use a different set of indices. (Resembles the well-known
"Distinct Subsequences" problem.) See also: Chapter 19 ex06 (LCS) and exercise 027
(is-subsequence) — here we count instead of testing.

Examples
--------
>>> solve("rabbbit", "rabbit")
3
>>> solve("babgbag", "bag")
5
>>> solve("abc", "")
1

Constraints
-----------
- 0 <= len(s), len(t) <= 1000. Python ints are exact, so no modulus is applied.

Hidden edge cases
-----------------
- Empty t occurs exactly once in any s (choose no positions), including empty s.
- t longer than s: 0.
- Long runs of one letter: "aaaa...a" (1000) with t = "aaa" gives C(1000, 3) — big numbers.

Hints
-----
1. ways(i, j) = occurrences of t[j:] in s[i:].
2. You may always skip s[i]; if s[i] == t[j] you may also use it.
3. In a 1D table over j, update j from right to left so each s[i] is used once per occurrence.

Follow-ups
----------
- Answer modulo 10^9+7 (required in fixed-width languages).
- Count distinct subsequences of s itself (a different DP with a "last occurrence" array).
- Speed up when t has few distinct letters: map each letter to the positions of t it fills.

Common wrong answers
--------------------
- Returning 0 for empty t.
- Updating the 1D array left to right, which lets one s[i] fill two consecutive positions.
- Counting distinct strings instead of distinct index sets.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(s: str, t: str) -> int:
    """Skip-or-use recursion, no caching."""
    raise NotImplementedError("TODO")


def memoised(s: str, t: str) -> int:
    raise NotImplementedError("TODO")


def tabulated(s: str, t: str) -> int:
    """dp[i][j] = occurrences of t[:j] in s[:i]."""
    raise NotImplementedError("TODO")


def solve(s: str, t: str) -> int:
    """One array over t, updated right to left."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s, t):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [("rabbbit", "rabbit"), ("babgbag", "bag"), ("abc", ""), ("", ""), ("", "a"), ("ab", "abc"),
             ("aaaa", "aa"), ("abcabc", "abc")]
    for s, t in cases:
        print(f"{s!r:10} contains {t!r:9} {solve(s, t)} times")
    big = solve("a" * 1000, "aaa")
    print(f"'a'*1000 contains 'aaa' {big} times (C(1000,3) = {1000 * 999 * 998 // 6})")
    print(f"all rungs agree on cases: "
          f"{all(brute_force(*c) == memoised(*c) == tabulated(*c) == minimal(*c) == solve(*c) for c in cases)}")


if __name__ == "__main__":
    main()
