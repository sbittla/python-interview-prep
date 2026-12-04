"""
Exercise 038 — Longest Stretch With At Most k Kinds          [Tier: ◆ Extended]
Chapter 45 · Sliding window · Intermediate · Pattern: Variable window + counts map · Target time: 20 min

Problem
-------
Given a sequence (a string, or a list of hashable items) and an integer k >= 0, return
the length of the longest contiguous stretch that contains at most k distinct items.
Also return the leftmost such stretch. With k = 2 over a row of fruit trees this is the
well-known "two baskets" puzzle (resembles "Fruit Into Baskets" and "Longest Substring
with At Most K Distinct Characters").
See also: Chapter 10 ex07 (longest substring without repeats), whose follow-ups mention
this variant. The twist: generic sequences, k = 0, and returning the leftmost window.

Examples
--------
>>> solve("eceba", 2)
3
>>> solve([1, 2, 3, 2, 2], 2)
4
>>> best_window("aabbcc", 1)
'aa'

Constraints
-----------
- 0 <= len(seq) <= 10^5
- 0 <= k <= 10^5

Hidden edge cases
-----------------
- k == 0: no item allowed, the answer is 0 (and the window is empty).
- k >= number of distinct items: the whole sequence.
- Ties: best_window returns the LEFTMOST longest stretch.
- Counts that drop to zero must be deleted, or len(counts) lies.

Hints
-----
1. Keep a dict item -> count for the current window.
2. When the dict has k + 1 keys, shrink from the left until one key disappears.

Follow-ups
----------
- Exactly k distinct: count them as atMost(k) - atMost(k - 1) (exercise 039).
- Streaming input: only the last-position variant avoids re-reading old items.

Common wrong answers
--------------------
- Decrementing counts but never deleting zero keys, so len(counts) stays too high.
- Shrinking by exactly one step with `if`: the window may still hold k + 1 kinds.
- Crashing on k == 0 (the window never becomes valid; left overtakes right).
"""
from __future__ import annotations

from collections import OrderedDict
from typing import Hashable, Sequence


def brute_force(seq: Sequence[Hashable], k: int) -> int:
    raise NotImplementedError("TODO")


def _window(seq: Sequence[Hashable], k: int) -> tuple[int, int]:
    """(length, start) of the leftmost longest valid window."""
    raise NotImplementedError("TODO")


def solve(seq: Sequence[Hashable], k: int) -> int:
    raise NotImplementedError("TODO")


def best_window(seq: Sequence[Hashable], k: int) -> Sequence[Hashable]:
    raise NotImplementedError("TODO")


def last_position(seq: Sequence[Hashable], k: int) -> int:
    """Jump the left edge past the item whose last occurrence is oldest."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(seq, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for seq, k in (("eceba", 2), ("aa", 1), ([1, 2, 1, 2, 3, 3, 3], 2), ("abc", 0),
                   ("abaccc", 5), ("", 2), ("aabbcc", 1)):
        print(f"k={k} seq={seq!r}: longest={solve(seq, k)} leftmost window={best_window(seq, k)!r}")
    trees = [3, 3, 3, 1, 2, 1, 1, 2, 3, 3, 4]
    print(f"two baskets over {trees}: {solve(trees, 2)} fruits")
    sample = "abcbbcaaddcabba"
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"last-position variant agrees: {all(last_position(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"minimal version: {minimal(sample, 2)}")


if __name__ == "__main__":
    main()
