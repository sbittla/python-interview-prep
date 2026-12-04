"""
Exercise 016 — Same Letter Pattern (Isomorphic Strings)     [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Beginner · Pattern: Bijection with two maps · Target time: 10 min

Problem
-------
Two strings s and t are "pattern-equal" if you can replace every character of s by a
character so that s becomes t, where each character always maps to the same character
and no two different characters map to the same one (a one-to-one mapping). A
character may map to itself. Return True or False.
(Resembles the well-known "Isomorphic Strings" problem.)

Examples
--------
>>> solve("egg", "add")
True
>>> solve("foo", "bar")
False
>>> solve("badc", "baba")
False

Constraints
-----------
- 0 <= len(s), len(t) <= 5 * 10^4
- Any characters, including Unicode.

Hidden edge cases
-----------------
- Different lengths: False immediately.
- Many-to-one ("ab" -> "aa"): a single s->t map says True; you also need t->s.
- One-to-many ("aa" -> "ab"): caught by the s->t map.
- Empty strings: True.

Hints
-----
1. A forward map alone allows two letters of s to land on the same letter of t.
2. Either keep a reverse map, or compare the "shape" of the strings: replace each
   character by the index of its first occurrence.

Follow-ups
----------
- Word pattern: map letters of a pattern to whole words ("abba", "dog cat cat dog").
- Group a list of words by pattern (use the shape tuple as a dict key).
- Find all words in a dictionary matching a pattern like "abb".

Common wrong answers
--------------------
- Checking only s->t, which accepts "ab" vs "aa".
- `len(set(s)) == len(set(t))` alone: "aab" vs "abb" passes that test but is not a
  match (the pair set from zip is what makes the one-liner correct).
- Forgetting the length check, so zip() silently truncates.
"""
from __future__ import annotations


def brute_force(s: str, t: str) -> bool:
    raise NotImplementedError("TODO")


def shape(s: str) -> tuple[int, ...]:
    """Replace each character by the order in which it first appeared."""
    raise NotImplementedError("TODO")


def solve(s: str, t: str) -> bool:
    """Two maps checked together: a true one-to-one mapping."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(s, t):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [("egg", "add"), ("foo", "bar"), ("paper", "title"), ("badc", "baba"), ("ab", "aa"),
             ("aa", "ab"), ("", ""), ("abc", "ab"), ("aab", "abb"), ("éé", "zz")]
    for s, t in cases:
        print(f"{ascii(s)} ~ {ascii(t)} -> {solve(s, t)}")
    print(f"shape of 'paper' = {shape('paper')}, of 'title' = {shape('title')}")
    print(f"brute force agrees: {all(brute_force(s, t) == solve(s, t) for s, t in cases)}")
    print(f"minimal agrees: {all(minimal(s, t) == solve(s, t) for s, t in cases)}")


if __name__ == "__main__":
    main()
