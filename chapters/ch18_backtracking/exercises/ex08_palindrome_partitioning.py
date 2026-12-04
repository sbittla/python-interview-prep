"""
Exercise 08 — Palindrome partitioning              [Tier: ★ Core]
Chapter 18 · Pattern: backtracking over cut positions + precomputed table · Target time: 15 min

Problem
-------
Split string `s` into pieces so that every piece is a palindrome. Return all such splits, each as
a list of pieces, ordered by where the cuts fall (shorter first piece first).

Examples
--------
>>> solve("aab")
[['a', 'a', 'b'], ['aa', 'b']]

Constraints
-----------
- 1 <= len(s) <= 16, lowercase letters

Hints
-----
- The choice at each step is "where does the next piece end?" — try every end index.
- Only recurse when s[start:end+1] is a palindrome.
- Precompute is_pal[i][j] with DP (s[i] == s[j] and is_pal[i+1][j-1]) so each check is O(1).

Your task
---------
Implement `brute_force` (all 2^(n-1) cut patterns), `solve` (backtracking + palindrome table).

Follow-ups
----------
- Minimum number of cuts (Chapter 19 — that is DP, not backtracking).
- Count the partitions without listing them (DP over prefixes).
"""
from __future__ import annotations


def _is_palindrome(t: str) -> bool:
    return t == t[::-1]


def brute_force(s: str) -> list[list[str]]:
    raise NotImplementedError("TODO")


def solve(s: str) -> list[list[str]]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("solve('aab')   =", solve("aab"))
    print("solve('a')     =", solve("a"))
    print("solve('racecar') =", solve("racecar"))
    print("solve('abba')  =", solve("abba"))
    print("brute agrees on 'aabbaa':",
          sorted(solve("aabbaa")) == sorted(brute_force("aabbaa")))
    print("partitions of 'a'*10 =", len(solve("a" * 10)), "(2^9 = 512)")


if __name__ == "__main__":
    main()
