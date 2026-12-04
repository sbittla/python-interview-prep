"""
Exercise 013 — Shortest Palindrome by Prepending            [Tier: ◆ Extended]
Chapter 45 · Arrays and strings · Advanced · Pattern: Prefix function (KMP failure table) · Target time: 30 min

Problem
-------
You may only ADD characters to the FRONT of a string `s`. Return the shortest
palindrome you can make this way. Equivalently: find the longest prefix of `s` that is a
palindrome, then prepend the reverse of the remaining suffix.
(Resembles the well-known "Shortest Palindrome" problem.)
See also: Chapter 21 ex08 (KMP and the Z-function), which names this as a follow-up.

Examples
--------
>>> solve("aacecaaa")
'aaacecaaa'
>>> solve("abcd")
'dcbabcd'
>>> solve("")
''

Constraints
-----------
- 0 <= len(s) <= 5 * 10^4
- s may contain any characters, including '#' and other symbols.

Hidden edge cases
-----------------
- s already a palindrome: return it unchanged.
- All the same character ("aaaa"): unchanged.
- A long string like "a" * 25000 + "b" + "a" * 25000 + "c": the quadratic check
  takes billions of character comparisons in the worst case; linear is required.
- The textbook separator '#' can appear inside s. Joining s + "#" + reversed(s) then
  lets a match run across the separator and produces a wrong answer. Use a separator
  that cannot equal any character (e.g. None in a list).

Hints
-----
1. The longest palindromic prefix of s equals the longest prefix of s that is also a
   suffix of reversed(s).
2. "Longest prefix that is also a suffix" is exactly what the KMP prefix function
   computes for the last position of s + SEP + reversed(s).

Approach ladder
---------------
1. Brute force — for k = n, n-1, ..., test whether s[:k] is a palindrome.
   O(n^2) time, O(n) space for the slices.
2. Optimal — prefix function over s + [SEP] + reversed(s); its last value is the length
   of the longest palindromic prefix. O(n) time, O(n) space. We move up because the
   failure table reuses every earlier comparison instead of restarting.
3. Alternatives — rolling hash (Rabin-Karp; O(n) expected, risk of collisions) or
   Manacher's algorithm (O(n), more code).

Complexity
----------
Optimal: O(n) time, O(n) extra space.

Follow-ups
----------
- Shortest palindrome by APPENDING to the end (mirror: longest palindromic suffix).
- Minimum insertions anywhere to make a palindrome (DP on the LCS with the reverse, O(n^2)).
- Count all palindromic prefixes in O(n) with the same failure table (follow the chain).

Common wrong answers
--------------------
- Using '#' as the separator when the alphabet is unrestricted.
- Returning reversed(s) + s (correct palindrome, not the shortest).
- Building the prefix function on s + reversed(s) with no separator: the match can
  be longer than s itself.
"""
from __future__ import annotations


def brute_force(s: str) -> str:
    for k in range(len(s), -1, -1):
        prefix = s[:k]
        if prefix == prefix[::-1]:
            return s[k:][::-1] + s
    return s  # unreachable: the empty prefix is a palindrome


def prefix_function(seq: list) -> list[int]:
    """pi[i] = length of the longest proper prefix of seq[:i+1] that is also its suffix."""
    pi = [0] * len(seq)
    for i in range(1, len(seq)):
        k = pi[i - 1]
        while k and seq[i] != seq[k]:
            k = pi[k - 1]
        if seq[i] == seq[k]:
            k += 1
        pi[i] = k
    return pi


def solve(s: str) -> str:
    """Longest palindromic prefix via the KMP failure table, separator = None."""
    if not s:
        return s
    combined = list(s) + [None] + list(reversed(s))
    keep = prefix_function(combined)[-1]
    return s[keep:][::-1] + s


# Minimal interview version (quadratic worst case; fine for short inputs)
def minimal(s):
    r = s[::-1]
    for i in range(len(s) + 1):
        if s.startswith(r[i:]):
            return r[:i] + s


def main() -> None:
    cases = ["aacecaaa", "abcd", "", "a", "aaaa", "abab", "racecar", "#a", "ab#ba#c"]
    for s in cases:
        print(f"{s!r} -> {solve(s)!r}")
    big = "a" * 25_000 + "b" + "a" * 25_000 + "c"
    out = solve(big)
    print(f"50002-char case: characters added = {len(out) - len(big)}, palindrome: {out == out[::-1]}")
    print(f"brute force agrees: {all(brute_force(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")
    naive = lambda t: t[prefix_function(list(t + '#' + t[::-1]))[-1]:][::-1] + t  # noqa: E731
    print(f"'#' separator bug on '#a': {naive('#a')!r} vs correct {solve('#a')!r}")


if __name__ == "__main__":
    main()
