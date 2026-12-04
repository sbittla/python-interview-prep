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

Approach ladder
---------------
1. Brute force — copy the magazine into a list and `remove` each note character.
   O(n * m) time because list.remove is linear.
2. Optimal — count the magazine in a dict, then decrement per note character with
   early exit. O(n + m) time, O(k) space for k distinct characters. We move up because
   a count lookup is O(1).
3. Counter one-liner — `not Counter(note) - Counter(magazine)`; same complexity, no
   early exit.

Complexity
----------
Optimal: O(n + m) time, O(k) extra space.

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
    pool = list(magazine)
    for ch in note:
        if ch not in pool:
            return False
        pool.remove(ch)
    return True


def solve(note: str, magazine: str) -> bool:
    """Count the magazine, spend while reading the note, exit early."""
    if len(note) > len(magazine):
        return False
    counts: dict[str, int] = {}
    for ch in magazine:
        counts[ch] = counts.get(ch, 0) + 1
    for ch in note:
        left = counts.get(ch, 0)
        if left == 0:
            return False
        counts[ch] = left - 1
    return True


def missing(note: str, magazine: str) -> dict[str, int]:
    """Characters still needed, sorted by character for a stable display."""
    short = Counter(note) - Counter(magazine)
    return dict(sorted(short.items()))


# Minimal interview version
def minimal(note, magazine):
    return not Counter(note) - Counter(magazine)


def main() -> None:
    cases = [("aa", "aab"), ("aa", "ab"), ("", ""), ("A", "a"), ("a b", "ab"), ("a b", "b a"),
             ("abc", "ab"), ("Hello!", "hello")]
    for note, mag in cases:
        print(f"note={note!r} magazine={mag!r} -> {solve(note, mag)}, missing {missing(note, mag)}")
    print(f"brute force agrees: {all(brute_force(n, g) == solve(n, g) for n, g in cases)}")
    print(f"minimal agrees: {all(minimal(n, g) == solve(n, g) for n, g in cases)}")


if __name__ == "__main__":
    main()
