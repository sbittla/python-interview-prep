"""
Exercise 047 — k-th Smallest Pair Distance                   [Tier: ◆ Extended]
Chapter 45 · Binary search · Advanced · Pattern: Binary search on the answer + two-pointer count · Target time: 35 min

Problem
-------
Given a list of integers and k, consider the distance |nums[i] - nums[j]| of every pair
of positions i < j. Return the k-th smallest of these n(n-1)/2 distances (1-based,
counting duplicates). (Resembles the well-known "Find K-th Smallest Pair Distance".)
See also: Chapter 11 ex05 (k-th smallest in a sorted matrix), which uses the same
"search the value space, count how many are <= mid" idea.

Examples
--------
>>> solve([1, 3, 1], 1)
0
>>> solve([1, 1, 1], 2)
0
>>> solve([1, 6, 1], 3)
5

Constraints
-----------
- 2 <= len(nums) <= 10^4, 0 <= nums[i] <= 10^6
- 1 <= k <= n(n-1)/2

Hidden edge cases
-----------------
- Many equal values: lots of zero distances.
- k = n(n-1)/2: the largest distance, max - min.
- Two elements: the only distance.

Hints
-----
1. Instead of listing distances, ask: how many pairs have distance <= d? That count
   grows with d.
2. In a sorted list, count pairs with distance <= d using two pointers: for each right
   end, move the left end until a[right] - a[left] <= d; add right - left.
3. Search for the smallest d whose count is >= k; it is always a real distance.

Follow-ups
----------
- k-th smallest pair SUM (same count-then-search pattern).
- k-th smallest fraction from a sorted list of primes.

Common wrong answers
--------------------
- Searching for the first d with count == k (the count can jump past k).
- Counting with a fresh left pointer per right end (O(n^2) per step).
- Forgetting to sort before the two-pointer count.
"""
from __future__ import annotations

import heapq
from itertools import combinations


def brute_force(nums: list[int], k: int) -> int:
    raise NotImplementedError("TODO")


def heap_version(nums: list[int], k: int) -> int:
    raise NotImplementedError("TODO")


def count_within(a: list[int], d: int) -> int:
    """Pairs in sorted `a` with distance <= d (two pointers, O(n))."""
    raise NotImplementedError("TODO")


def solve(nums: list[int], k: int) -> int:
    """Smallest d with count_within(d) >= k."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums, k in (([1, 3, 1], 1), ([1, 1, 1], 2), ([1, 6, 1], 3), ([4, 9], 1), ([9, 2, 7, 2, 5], 6)):
        print(f"k={k} in {nums}: {solve(nums, k)}")
    sample = [12, 3, 3, 40, 7, 19, 3, 25]
    total = len(sample) * (len(sample) - 1) // 2
    print(f"all {total} ranks agree with brute force: {all(brute_force(sample, k) == solve(sample, k) for k in range(1, total + 1))}")
    print(f"heap version agrees: {all(heap_version(sample, k) == solve(sample, k) for k in range(1, total + 1))}")
    big = list(range(0, 30_000, 3))
    print(f"n=10^4 median distance: {solve(big, len(big) * (len(big) - 1) // 4)}")
    print(f"minimal version: {minimal(sample, 10)}")


if __name__ == "__main__":
    main()
