"""
Exercise 019 — Longest Off-by-One Subsequence               [Tier: ◆ Extended]
Chapter 45 · Hash maps and sets · Beginner · Pattern: Frequency map + neighbour lookup · Target time: 10 min

Problem
-------
A list is "harmonious" if its maximum and minimum differ by EXACTLY 1. Return the length
of the longest harmonious subsequence of `nums` (any subset of positions, order kept —
order does not matter for the answer). Return 0 if there is none.
(Resembles the well-known "Longest Harmonious Subsequence" problem.)

Examples
--------
>>> solve([1, 3, 2, 2, 5, 2, 3, 7])
5
>>> solve([1, 2, 3, 4])
2
>>> solve([1, 1, 1, 1])
0

Constraints
-----------
- 0 <= len(nums) <= 2 * 10^4
- -10^9 <= nums[i] <= 10^9

Hidden edge cases
-----------------
- All equal values: max - min == 0, so the answer is 0, not len(nums).
- Empty list -> 0.
- Negative values and huge values: an array indexed by value is impossible.
- Values v and v + 1 both rare but v alone very common: v alone does not count.

Hints
-----
1. A subsequence is just a choice of elements — so only the COUNTS of values matter.
2. A harmonious choice uses exactly two values, v and v + 1.

Follow-ups
----------
- Max - min <= d instead of == 1: sort and use a sliding window.
- Return the subsequence (indices) itself.
- Stream of values: maintain the best length after each insertion.

Common wrong answers
--------------------
- Counting v + 1 even when it is absent (Counter returns 0, giving count[v] alone).
- Counting with a defaultdict(int) and reading d[v + 1] while iterating over d: the read
  inserts a key, raising "dictionary changed size during iteration" (Counter does not insert).
- Treating "subsequence" as "subarray" and using a window over the unsorted list.
"""
from __future__ import annotations

from collections import Counter


def brute_force(nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> int:
    """Count values, pair each value with value + 1."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [[1, 3, 2, 2, 5, 2, 3, 7], [1, 2, 3, 4], [1, 1, 1, 1], [], [-1, 0, -1, 5],
             [10**9, 10**9 - 1, 10**9]]
    for nums in cases:
        print(f"{nums} -> {solve(nums)}")
    print(f"brute force agrees: {all(brute_force(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
