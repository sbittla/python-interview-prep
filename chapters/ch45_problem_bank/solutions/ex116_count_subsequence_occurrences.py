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

Approach ladder
---------------
1. Brute force — recursion over "skip or use s[i]" without caching. Exponential
   (up to C(m, n) leaves), O(m) depth.
2. Memoised — cache ways(i, j). O(m n) time and space.
3. Tabulated — dp[i][j] for prefixes: dp[i][j] = dp[i-1][j] + (s[i-1] == t[j-1]) * dp[i-1][j-1].
   O(m n) time and space.
4. Space-optimised — one array over j, updated from j = n down to 1 for each character of s.
   O(m n) time, O(n) space. We move up because row i reads only row i-1, and the
   reverse order keeps the old values available.

Complexity
----------
Optimal: O(m n) time, O(n) space.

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

    def go(i: int, j: int) -> int:
        if j == len(t):
            return 1
        if len(s) - i < len(t) - j:
            return 0
        total = go(i + 1, j)
        if s[i] == t[j]:
            total += go(i + 1, j + 1)
        return total

    return go(0, 0)


def memoised(s: str, t: str) -> int:
    @lru_cache(maxsize=None)
    def ways(i: int, j: int) -> int:
        if j == len(t):
            return 1
        if len(s) - i < len(t) - j:
            return 0
        return ways(i + 1, j) + (ways(i + 1, j + 1) if s[i] == t[j] else 0)

    return ways(0, 0)


def tabulated(s: str, t: str) -> int:
    """dp[i][j] = occurrences of t[:j] in s[:i]."""
    m, n = len(s), len(t)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = 1
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j] + (dp[i - 1][j - 1] if s[i - 1] == t[j - 1] else 0)
    return dp[m][n]


def solve(s: str, t: str) -> int:
    """One array over t, updated right to left."""
    n = len(t)
    if n > len(s):
        return 0
    dp = [1] + [0] * n
    positions: dict[str, list[int]] = {}
    for j in range(n, 0, -1):  # descending positions per letter
        positions.setdefault(t[j - 1], []).append(j)
    for ch in s:
        for j in positions.get(ch, ()):
            dp[j] += dp[j - 1]
    return dp[n]


# Minimal interview version
def minimal(s, t):
    dp = [1] + [0] * len(t)
    for c in s:
        for j in range(len(t), 0, -1):
            if t[j - 1] == c:
                dp[j] += dp[j - 1]
    return dp[-1]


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
