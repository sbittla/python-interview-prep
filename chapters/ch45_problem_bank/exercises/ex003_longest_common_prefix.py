"""
Exercise 003 — Longest Common Prefix                        [Tier: ★ Core]
Chapter 45 · Arrays and strings · Beginner · Pattern: Vertical scan · Target time: 10 min

Problem
-------
Given a list of strings, return the longest string that is a prefix of every one of
them. Return "" when they share no prefix or the list is empty.
(Resembles the well-known "Longest Common Prefix" problem.)

Examples
--------
>>> solve(["flower", "flow", "flight"])
'fl'
>>> solve(["dog", "racecar", "car"])
''
>>> solve(["interview"])
'interview'

Constraints
-----------
- 0 <= len(strs) <= 200
- 0 <= len(strs[i]) <= 200
- Strings may contain any characters; comparison is case-sensitive.

Hidden edge cases
-----------------
- Empty list: return "" (min() of an empty list raises ValueError).
- A list containing "" anywhere: the answer is "".
- One string is a prefix of all the others (["ab", "abc", "abcd"]): answer "ab",
  and the scan must stop at the end of the shortest string without an IndexError.
- Identical strings: the answer is the whole string.

Hints
-----
1. Compare column by column: character 0 of every string, then character 1, ...
2. Stop at the first column where a string runs out or the characters differ.

Follow-ups
----------
- Many queries against a fixed list: build a trie and walk while a node has one child.
- Longest common suffix (reverse each string).
- Common prefix of two strings in O(log m) comparisons with binary search on length.

Common wrong answers
--------------------
- Indexing strs[0] without handling the empty list.
- Looping to len(strs[0]) and indexing shorter strings, raising IndexError.
- Using a set of first characters but forgetting to stop at the shortest string.
"""
from __future__ import annotations


def horizontal(strs: list[str]) -> str:
    """Shrink the candidate prefix until every string starts with it."""
    raise NotImplementedError("TODO")


def solve(strs: list[str]) -> str:
    """Vertical scan: column by column across all strings."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(strs):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [["flower", "flow", "flight"], ["dog", "racecar", "car"], ["interview"],
             ["ab", "abc", "abcd"], ["same", "same"], ["", "abc"], [], ["Ab", "ab"]]
    for strs in cases:
        print(f"{strs} -> {solve(strs)!r}")
    print(f"horizontal agrees: {all(horizontal(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
