"""
Exercise 017 — Build a Note from Magazine Letters           [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Beginner · Pattern: Frequency count with early exit · Target time: 10 min

Problem
-------
You want to write `note` by cutting characters out of `magazine`. Each character of the
magazine can be used at most once. Return True if the note can be built. Comparison is
case-sensitive and every character counts, including spaces and punctuation.
Also write `missing(note, magazine)`, returning a dict of character -> how many more of
it you would need (empty when the note can be built).
(Resembles the well-known "Ransom Note" problem.)

Examples
--------
>>> solve("aa", "aab")
True
>>> solve("aa", "ab")
False
>>> missing("Hello!", "hello")
{'!': 1, 'H': 1}

Constraints
-----------
- 0 <= len(note), len(magazine) <= 10^5
- Any characters.

Hidden edge cases
-----------------
- Empty note: always True, even with an empty magazine.
- Case matters: "A" cannot be cut from "a".
- note longer than magazine: False without counting anything.
- Spaces count as characters to cut.

Hints
-----
1. Count what the magazine offers once; then spend from those counts while reading the note.
2. Stop the moment a count would go negative.

Follow-ups
----------
- Lowercase letters only: a fixed array of 26 counts instead of a dict.
- The magazine is huge and the note small: count the NOTE instead and stream the
  magazine, stopping when every need reaches zero.
- Words instead of characters (cut whole words).

Common wrong answers
--------------------
- `set(note) <= set(magazine)` — ignores how many times each character is needed.
- `Counter(magazine) - Counter(note)` (wrong direction) computes the leftovers, not the
  shortfall, so it reports failure whenever the magazine has spare letters.
- Lowercasing both strings when the spec says case-sensitive.
"""
from __future__ import annotations

from collections import Counter


def brute_force(note: str, magazine: str) -> bool:
    raise NotImplementedError("TODO")


def solve(note: str, magazine: str) -> bool:
    """Count the magazine, spend while reading the note, exit early."""
    raise NotImplementedError("TODO")


def missing(note: str, magazine: str) -> dict[str, int]:
    """Characters still needed, sorted by character for a stable display."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(note, magazine):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [("aa", "aab"), ("aa", "ab"), ("", ""), ("A", "a"), ("a b", "ab"), ("a b", "b a"),
             ("abc", "ab"), ("Hello!", "hello")]
    for note, mag in cases:
        print(f"note={note!r} magazine={mag!r} -> {solve(note, mag)}, missing {missing(note, mag)}")
    print(f"brute force agrees: {all(brute_force(n, g) == solve(n, g) for n, g in cases)}")
    print(f"minimal agrees: {all(minimal(n, g) == solve(n, g) for n, g in cases)}")


if __name__ == "__main__":
    main()
