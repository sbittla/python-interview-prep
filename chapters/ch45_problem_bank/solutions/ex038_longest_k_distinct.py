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

Approach ladder
---------------
1. Brute force — for each start, extend with a set until it would exceed k kinds.
   O(n^2) time, O(k) space.
2. Optimal — shrinking window with a counts dict (delete keys at zero). Each index
   enters and leaves once: O(n) time, O(k) space.
3. Last-position variant — store each item's last index in an ordered dict; when there
   are k + 1 kinds, jump left past the oldest last index in O(1). Same O(n), fewer
   steps when windows are long; useful when the stream cannot be re-read.

Complexity
----------
Optimal: O(n) time, O(k) extra space.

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
    best = 0
    for i in range(len(seq)):
        kinds: set[Hashable] = set()
        for j in range(i, len(seq)):
            kinds.add(seq[j])
            if len(kinds) > k:
                break
            best = max(best, j - i + 1)
    return best


def _window(seq: Sequence[Hashable], k: int) -> tuple[int, int]:
    """(length, start) of the leftmost longest valid window."""
    counts: dict[Hashable, int] = {}
    left = best = best_start = 0
    for right, item in enumerate(seq):
        counts[item] = counts.get(item, 0) + 1
        while len(counts) > k:
            out = seq[left]
            counts[out] -= 1
            if counts[out] == 0:
                del counts[out]
            left += 1
        if right - left + 1 > best:
            best, best_start = right - left + 1, left
    return best, best_start


def solve(seq: Sequence[Hashable], k: int) -> int:
    return _window(seq, k)[0]


def best_window(seq: Sequence[Hashable], k: int) -> Sequence[Hashable]:
    length, start = _window(seq, k)
    return seq[start:start + length]


def last_position(seq: Sequence[Hashable], k: int) -> int:
    """Jump the left edge past the item whose last occurrence is oldest."""
    if k == 0:
        return 0
    last: OrderedDict[Hashable, int] = OrderedDict()
    left = best = 0
    for right, item in enumerate(seq):
        last.pop(item, None)
        last[item] = right                    # most recent at the end
        if len(last) > k:
            _, oldest = last.popitem(last=False)
            left = oldest + 1
        best = max(best, right - left + 1)
    return best


# Minimal interview version
def minimal(seq, k):
    from collections import Counter
    count, left, best = Counter(), 0, 0
    for right, x in enumerate(seq):
        count[x] += 1
        while len(count) > k:
            count[seq[left]] -= 1
            if not count[seq[left]]:
                del count[seq[left]]
            left += 1
        best = max(best, right - left + 1)
    return best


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
