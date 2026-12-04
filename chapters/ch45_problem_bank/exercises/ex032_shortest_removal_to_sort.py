"""
Exercise 032 — Shortest Slice to Remove to Leave a Sorted List  [Tier: ◆ Extended]
Chapter 45 · Two pointers · Advanced · Pattern: Sorted prefix + sorted suffix, stitch with two pointers · Target time: 30 min

Problem
-------
Given a list of integers, remove exactly one contiguous slice (possibly empty) so that
the remaining elements, kept in order, form a non-decreasing list. Return the minimum
length of the slice you must remove. (Resembles the well-known "Shortest Subarray to be
Removed to Make Array Sorted" problem.)

Examples
--------
>>> solve([1, 2, 3, 10, 4, 2, 3, 5])
3
>>> solve([5, 4, 3, 2, 1])
4
>>> solve([1, 2, 3])
0

Constraints
-----------
- 0 <= len(arr) <= 10^5
- -10^9 <= arr[i] <= 10^9

Hidden edge cases
-----------------
- Already sorted (including empty and single-element lists): 0.
- Strictly decreasing: keep any one element, remove n - 1.
- Equal neighbours are fine (non-decreasing, not strictly increasing).
- The best removal may be a pure prefix or a pure suffix.

Hints
-----
1. Whatever survives is "some prefix + some suffix". Both must already be sorted, so
   they live inside the longest sorted prefix and the longest sorted suffix.
2. For each prefix end i, the suffix must start at the first j with arr[j] >= arr[i].
   As i moves right, that j never moves left.

Follow-ups
----------
- Return the slice bounds, not just its length.
- Allow removing up to two slices (harder; think DP over states).
- Strictly increasing instead of non-decreasing: change >= to >.

Common wrong answers
--------------------
- Returning n - (longest non-decreasing run): the kept part need not be contiguous.
- Answering n - LIS: you may remove only ONE contiguous slice.
- Forgetting the pure-prefix / pure-suffix candidates.
- Restarting j for every i, which makes it O(n^2).
"""
from __future__ import annotations


def _is_sorted(xs: list[int]) -> bool:
    return all(x <= y for x, y in zip(xs, xs[1:]))


def brute_force(arr: list[int]) -> int:
    """Try every slice arr[i:j]; O(n^3)."""
    raise NotImplementedError("TODO")


def with_flags(arr: list[int]) -> int:
    """O(n^2): precomputed sorted-prefix/suffix flags, test every (i, j)."""
    raise NotImplementedError("TODO")


def solve(arr: list[int]) -> int:
    """Longest sorted prefix and suffix, stitched with a monotone second pointer."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(arr):
    raise NotImplementedError("TODO")


def main() -> None:
    for arr in ([1, 2, 3, 10, 4, 2, 3, 5], [5, 4, 3, 2, 1], [1, 2, 3], [], [7],
                [1, 2, 3, 3, 0, 3], [10, 1, 2, 3], [1, 2, 3, 0]):
        print(f"shortest removal for {arr}: {solve(arr)}")
    sample = [2, 6, 3, 9, 1, 4, 5, 8]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"prefix/suffix flags agree: {with_flags(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
