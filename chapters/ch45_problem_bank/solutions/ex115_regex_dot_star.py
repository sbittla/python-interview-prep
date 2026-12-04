"""
Exercise 115 — Pattern Matching With '.' and '*'               [Tier: ★ Core]
Chapter 45 · Dynamic programming · Advanced · Pattern: Two-sequence DP with a "zero or more" transition · Target time: 40 min

Problem
-------
Implement whole-string matching for a tiny pattern language: a letter matches itself,
'.' matches any single character, and 'x*' (any letter or '.' followed by '*') matches
zero or more copies of x. The pattern must match the entire text, not a substring.
(Resembles the well-known "Regular Expression Matching" problem.)

Examples
--------
>>> solve("aa", "a")
False
>>> solve("aa", "a*")
True
>>> solve("mississippi", "mis*is*p*.")
False

Constraints
-----------
- 0 <= len(text), len(pattern) <= 30; text has lowercase letters; pattern has lowercase
  letters, '.' and '*'.
- Every '*' follows a letter or '.' (never first, never "**").

Hidden edge cases
-----------------
- Empty text against "a*b*c*": True (every starred piece matches zero times).
- Empty pattern matches only empty text.
- ".*" matches anything, including "".
- "a*a" against "a": the star must be able to match zero so the final 'a' is used.

Hints
-----
1. match(i, j): does text[i:] match pattern[j:]?
2. If pattern[j+1] is '*', either skip "x*" entirely (j+2) or, when text[i] matches x,
   consume one character and stay at j.
3. Otherwise the first characters must match and you move to (i+1, j+1).

Approach ladder
---------------
1. Brute force — the recursion above without a cache. Exponential in the worst case
   (e.g. "a*a*a*a*...b" against "aaaa..."), O(m + n) depth.
2. Memoised — cache match(i, j). O(m n) time and space.
3. Tabulated — dp[i][j] filled from the ends (i = m..0, j = n..0). O(m n) time and space.
4. Space-optimised — row i needs only row i+1: two rows of length n+1. O(m n) time,
   O(n) space. We move up because the memo grid is filled in a fixed order anyway.

Complexity
----------
Optimal: O(m n) time, O(n) space.

Follow-ups
----------
- Add '+' (one or more) and '?' (zero or one).
- Wildcard matching ('?' and '*' meaning any sequence) — a close cousin with simpler stars.
- Compile the pattern to an NFA and simulate it (Thompson's construction).

Common wrong answers
--------------------
- Treating '*' as "any sequence" (that is wildcard matching, not this problem).
- Only trying "one more repetition" for a star and never "zero repetitions".
- Checking text[i] before confirming i < len(text).
"""
from __future__ import annotations

from functools import lru_cache


def _first(text: str, i: int, pattern: str, j: int) -> bool:
    return i < len(text) and pattern[j] in (text[i], ".")


def brute_force(text: str, pattern: str) -> bool:
    """Plain recursion."""

    def match(i: int, j: int) -> bool:
        if j == len(pattern):
            return i == len(text)
        if j + 1 < len(pattern) and pattern[j + 1] == "*":
            return match(i, j + 2) or (_first(text, i, pattern, j) and match(i + 1, j))
        return _first(text, i, pattern, j) and match(i + 1, j + 1)

    return match(0, 0)


def memoised(text: str, pattern: str) -> bool:
    @lru_cache(maxsize=None)
    def match(i: int, j: int) -> bool:
        if j == len(pattern):
            return i == len(text)
        if j + 1 < len(pattern) and pattern[j + 1] == "*":
            return match(i, j + 2) or (_first(text, i, pattern, j) and match(i + 1, j))
        return _first(text, i, pattern, j) and match(i + 1, j + 1)

    return match(0, 0)


def tabulated(text: str, pattern: str) -> bool:
    """dp[i][j]: text[i:] matches pattern[j:]."""
    m, n = len(text), len(pattern)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[m][n] = True
    for i in range(m, -1, -1):
        for j in range(n - 1, -1, -1):
            first = _first(text, i, pattern, j)
            if j + 1 < n and pattern[j + 1] == "*":
                dp[i][j] = dp[i][j + 2] or (first and dp[i + 1][j])
            else:
                dp[i][j] = first and dp[i + 1][j + 1]
    return dp[0][0]


def solve(text: str, pattern: str) -> bool:
    """Two rows: `below` is row i+1, `cur` is row i."""
    m, n = len(text), len(pattern)
    below = [False] * (n + 1)  # row m+1 never exists; only read when i < m
    for i in range(m, -1, -1):
        cur = [False] * (n + 1)
        cur[n] = i == m
        for j in range(n - 1, -1, -1):
            first = _first(text, i, pattern, j)
            if j + 1 < n and pattern[j + 1] == "*":
                cur[j] = cur[j + 2] or (first and below[j])
            else:
                cur[j] = first and below[j + 1]
        below = cur
    return below[0]


# Minimal interview version
def minimal(s, p):
    @lru_cache(maxsize=None)
    def go(i, j):
        if j == len(p):
            return i == len(s)
        first = i < len(s) and p[j] in (s[i], ".")
        if j + 1 < len(p) and p[j + 1] == "*":
            return go(i, j + 2) or (first and go(i + 1, j))
        return first and go(i + 1, j + 1)

    return go(0, 0)


def main() -> None:
    cases = [("aa", "a"), ("aa", "a*"), ("ab", ".*"), ("aab", "c*a*b"), ("mississippi", "mis*is*p*."),
             ("mississippi", "mis*is*ip*."), ("", "a*b*c*"), ("", ""), ("a", ""), ("a", "a*a"), ("abc", "a.c")]
    for text, pattern in cases:
        print(f"{text!r:14} ~ {pattern!r:14} -> {solve(text, pattern)}")
    hard_text, hard_pat = "a" * 30, "a*" * 14 + "b"
    print(f"30 a's vs (a*)x14 + 'b' -> {solve(hard_text, hard_pat)} (brute force would explode here)")
    print(f"all rungs agree on cases: "
          f"{all(brute_force(*c) == memoised(*c) == tabulated(*c) == minimal(*c) == solve(*c) for c in cases)}")


if __name__ == "__main__":
    main()
