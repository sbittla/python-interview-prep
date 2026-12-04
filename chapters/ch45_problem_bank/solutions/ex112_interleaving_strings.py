"""
Exercise 112 — Is One String an Interleaving of Two Others?    [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Intermediate · Pattern: Two-sequence prefix DP with a rolling row · Target time: 30 min

Problem
-------
Given strings a, b and c, decide whether c can be formed by merging a and b while keeping
the left-to-right order of characters from each (like riffle-shuffling two decks). Every
character of a and b must be used exactly once. (Resembles the well-known "Interleaving
String" problem.) See also: Chapter 19 ex06 (LCS) — the same (i, j) prefix grid.

Examples
--------
>>> solve("aabcc", "dbbca", "aadbbcbcac")
True
>>> solve("aabcc", "dbbca", "aadbbbaccc")
False
>>> solve("", "", "")
True

Constraints
-----------
- 0 <= len(a), len(b) <= 100; len(c) is arbitrary (but must equal len(a) + len(b) to succeed).

Hidden edge cases
-----------------
- Length mismatch: False immediately (also avoids index errors).
- One string empty: the answer is simply b == c (or a == c).
- Shared characters: a greedy "take from a whenever it matches" fails —
  a = "ab", b = "ac", c = "acab" needs b's 'a' first.

Hints
-----
1. ok(i, j): can a[:i] and b[:j] interleave into c[:i+j]?
2. ok(i, j) is True if (ok(i-1, j) and a[i-1] == c[i+j-1]) or (ok(i, j-1) and b[j-1] == c[i+j-1]).
3. Row i only needs row i-1: keep one array over j.

Approach ladder
---------------
1. Brute force — recursion that tries taking the next char from a or from b. O(2^(m+n))
   time in the worst case (e.g. a = b = "aaaa...b"), O(m+n) depth.
2. Memoised — cache the recursion on (i, j). O(m n) time and space, O(m+n) depth.
3. Tabulated — (m+1) x (n+1) boolean table. O(m n) time and space.
4. Space-optimised — one row of n+1 booleans. O(m n) time, O(n) space (choose b as the
   shorter string for O(min(m, n))). We move up because row i reads only row i-1 and
   the current row's left neighbour.

Complexity
----------
Optimal: O(m n) time, O(min(m, n)) space.

Follow-ups
----------
- Return one interleaving pattern (which string each character of c came from).
- Count the number of distinct ways (same table, sums instead of ors).
- Three strings interleaving into a fourth (3D table).

Common wrong answers
--------------------
- Two pointers with a greedy preference — fails when both strings match the next character.
- Forgetting the length check, so "a", "b", "abx" returns True.
- Initialising only dp[0][0] and forgetting the first row/column (one string used alone).
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(a: str, b: str, c: str) -> bool:
    """Try both choices at every step, no caching."""
    if len(a) + len(b) != len(c):
        return False

    def go(i: int, j: int) -> bool:
        if i + j == len(c):
            return True
        k = i + j
        return (i < len(a) and a[i] == c[k] and go(i + 1, j)) or (j < len(b) and b[j] == c[k] and go(i, j + 1))

    return go(0, 0)


def memoised(a: str, b: str, c: str) -> bool:
    if len(a) + len(b) != len(c):
        return False

    @lru_cache(maxsize=None)
    def go(i: int, j: int) -> bool:
        if i + j == len(c):
            return True
        k = i + j
        return (i < len(a) and a[i] == c[k] and go(i + 1, j)) or (j < len(b) and b[j] == c[k] and go(i, j + 1))

    return go(0, 0)


def tabulated(a: str, b: str, c: str) -> bool:
    """ok[i][j]: a[:i] and b[:j] interleave to c[:i+j]."""
    m, n = len(a), len(b)
    if m + n != len(c):
        return False
    ok = [[False] * (n + 1) for _ in range(m + 1)]
    ok[0][0] = True
    for i in range(m + 1):
        for j in range(n + 1):
            if i and ok[i - 1][j] and a[i - 1] == c[i + j - 1]:
                ok[i][j] = True
            if j and ok[i][j - 1] and b[j - 1] == c[i + j - 1]:
                ok[i][j] = True
    return ok[m][n]


def solve(a: str, b: str, c: str) -> bool:
    """One row over the shorter string."""
    if len(a) + len(b) != len(c):
        return False
    if len(b) > len(a):
        a, b = b, a  # interleaving is symmetric in a and b
    m, n = len(a), len(b)
    row = [False] * (n + 1)
    for i in range(m + 1):
        for j in range(n + 1):
            if i == 0 and j == 0:
                row[0] = True
                continue
            from_a = i > 0 and row[j] and a[i - 1] == c[i + j - 1]
            from_b = j > 0 and row[j - 1] and b[j - 1] == c[i + j - 1]
            row[j] = from_a or from_b
    return row[n]


# Minimal interview version
def minimal(a, b, c):
    if len(a) + len(b) != len(c):
        return False
    dp = [True] + [False] * len(b)
    for j in range(1, len(b) + 1):
        dp[j] = dp[j - 1] and b[j - 1] == c[j - 1]
    for i in range(1, len(a) + 1):
        dp[0] = dp[0] and a[i - 1] == c[i - 1]
        for j in range(1, len(b) + 1):
            dp[j] = (dp[j] and a[i - 1] == c[i + j - 1]) or (dp[j - 1] and b[j - 1] == c[i + j - 1])
    return dp[-1]


def main() -> None:
    cases = [
        ("aabcc", "dbbca", "aadbbcbcac"),
        ("aabcc", "dbbca", "aadbbbaccc"),
        ("", "", ""),
        ("", "abc", "abc"),
        ("a", "b", "abx"),
        ("ab", "ac", "acab"),
        ("abc", "abc", "aabbcc"),
    ]
    for a, b, c in cases:
        print(f"a={a!r:8} b={b!r:8} c={c!r:13} -> {solve(a, b, c)}")
    hard_a, hard_b = "a" * 100, "a" * 99 + "b"
    print(f"100 a's + (99 a's then b) vs c ending in 'ba': {solve(hard_a, hard_b, 'a' * 198 + 'ba')}")
    print(f"same strings, c starting with 'b': {solve(hard_a, hard_b, 'b' + 'a' * 199)}")
    print(f"all rungs agree on the small cases: "
          f"{all(brute_force(*t) == memoised(*t) == tabulated(*t) == minimal(*t) == solve(*t) for t in cases)}")


if __name__ == "__main__":
    main()
