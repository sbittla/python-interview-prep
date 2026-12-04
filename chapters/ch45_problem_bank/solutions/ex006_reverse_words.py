"""
Exercise 006 — Reverse the Words in a Sentence              [Tier: ★ Core]
Chapter 45 · Arrays and strings · Beginner · Pattern: Token scan from the right · Target time: 10 min

Problem
-------
A string contains words separated by one or more spaces, possibly with leading or
trailing spaces. Return the words in reverse order, joined by exactly one space, with
no leading or trailing spaces. A word is a maximal run of non-space characters.
Write the optimal version WITHOUT `str.split` (an interviewer may ask, to see you scan
indices yourself). (Resembles the well-known "Reverse Words in a String" problem.)

Examples
--------
>>> solve("the sky is blue")
'blue is sky the'
>>> solve("  hello   world  ")
'world hello'
>>> solve("a")
'a'

Constraints
-----------
- 0 <= len(s) <= 10^4
- s holds printable ASCII; only the space character ' ' separates words.

Hidden edge cases
-----------------
- Only spaces, or the empty string: return "".
- Runs of several spaces between words must collapse to one.
- Punctuation stays attached to its word ("hi, there" -> "there hi,").
- Tabs are NOT separators here; `s.split()` with no argument would split on them.

Hints
-----
1. Walk from the end: skip spaces, then find where the current word starts.
2. Collect words in a list and join once — repeated `+=` on strings can be quadratic.

Approach ladder
---------------
1. Built-in — `" ".join(reversed(s.split(" ")))` breaks on repeated spaces; the
   correct one-liner filters empty tokens. O(n) time and space.
2. Optimal (no split) — scan right to left with two indices, slice each word out and
   append it. O(n) time, O(n) space for the output. We move up only because the
   interviewer banned the built-in; the complexity is the same.

Complexity
----------
O(n) time, O(n) space (the output itself is O(n)).

Follow-ups
----------
- In place on a mutable character array: reverse the whole array, then reverse each
  word, then compact the spaces (O(1) extra space).
- Reverse the characters inside each word but keep word order.
- Treat any whitespace as a separator (use str.isspace).

Common wrong answers
--------------------
- `s.split(" ")` keeps empty strings for repeated spaces, producing double spaces.
- `s.split()` silently treats tabs and newlines as separators, which this spec forbids.
- Building the answer with `result = word + " " + result` — O(n^2) copying.
"""
from __future__ import annotations


def builtin(s: str) -> str:
    """Split on single spaces and drop the empty tokens."""
    return " ".join(w for w in reversed(s.split(" ")) if w)


def solve(s: str) -> str:
    """Scan right to left with two indices; no str.split."""
    words: list[str] = []
    i = len(s) - 1
    while i >= 0:
        while i >= 0 and s[i] == " ":
            i -= 1
        if i < 0:
            break
        end = i
        while i >= 0 and s[i] != " ":
            i -= 1
        words.append(s[i + 1:end + 1])
    return " ".join(words)


# Minimal interview version
def minimal(s):
    return " ".join(reversed([w for w in s.split(" ") if w]))


def main() -> None:
    cases = ["the sky is blue", "  hello   world  ", "a", "", "     ", "hi, there!", "x\ty z"]
    for s in cases:
        print(f"{s!r} -> {solve(s)!r}")
    print(f"built-in agrees: {all(builtin(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
