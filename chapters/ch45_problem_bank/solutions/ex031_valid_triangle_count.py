"""
Exercise 031 — Count Triangle-Forming Triples                [Tier: ◆ Extended]
Chapter 45 · Two pointers · Intermediate · Pattern: Sort + fix the largest + count in bulk · Target time: 20 min

Problem
-------
Given a list of non-negative integers (stick lengths), count the triples of positions
i < j < k whose three lengths can form a triangle with positive area: each pair of
sides must sum to strictly more than the third. (Resembles the well-known "Valid
Triangle Number" problem.)

Examples
--------
>>> solve([2, 2, 3, 4])
3
>>> solve([4, 2, 3, 4])
4
>>> solve([1, 1, 2])
0

Constraints
-----------
- 0 <= len(nums) <= 1000
- 0 <= nums[i] <= 1000

Hidden edge cases
-----------------
- Fewer than three sticks: 0.
- Degenerate triples (1, 1, 2) do not count: the inequality is strict.
- Zeros can never be part of a triangle.
- Equal values at different positions are different triples (count by position).

Hints
-----
1. After sorting a <= b <= c, only one inequality matters: a + b > c.
2. Fix c as the largest. If nums[lo] + nums[hi] > c, then every index between lo and
   hi also works with hi — count them all at once.

Approach ladder
---------------
1. Brute force — test every triple. O(n^3) time. 1.7 * 10^8 checks at n = 1000: too slow.
2. Sort + binary search — for every pair (i, j), bisect for how many k have
   nums[k] < nums[i] + nums[j]. O(n^2 log n).
3. Optimal — sort, fix the largest index k, two pointers lo=0, hi=k-1: if the pair
   works, add hi - lo and move hi down; otherwise move lo up. O(n^2) time, O(1) space.

Complexity
----------
Optimal: O(n^2) time, O(1) extra space besides the sort.

Follow-ups
----------
- Count only distinct value-triples (dedupe, careful with equal sides).
- Return the triangle with the largest perimeter (sort descending, first valid window
  of three consecutive values).

Common wrong answers
--------------------
- Checking only a + b >= c (counts degenerate triangles).
- Fixing the smallest side instead of the largest: the counting step stops being
  monotone.
- Adding 1 instead of hi - lo when the pair works (misses the bulk count).
"""
from __future__ import annotations

from bisect import bisect_left
from itertools import combinations


def brute_force(nums: list[int]) -> int:
    return sum(1 for a, b, c in combinations(nums, 3) if a + b > c and a + c > b and b + c > a)


def sort_and_bisect(nums: list[int]) -> int:
    """For each pair (i, j) count k > j with a[k] < a[i] + a[j]."""
    a = sorted(nums)
    total = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            total += bisect_left(a, a[i] + a[j], j + 1) - (j + 1)
    return total


def solve(nums: list[int]) -> int:
    """Fix the largest side; count valid (lo, hi) pairs in bulk."""
    a = sorted(nums)
    total = 0
    for k in range(len(a) - 1, 1, -1):
        lo, hi = 0, k - 1
        while lo < hi:
            if a[lo] + a[hi] > a[k]:
                total += hi - lo          # every lo' in [lo, hi) also pairs with hi
                hi -= 1
            else:
                lo += 1
    return total


# Minimal interview version
def minimal(nums):
    a, total = sorted(nums), 0
    for k in range(2, len(a)):
        lo, hi = 0, k - 1
        while lo < hi:
            if a[lo] + a[hi] > a[k]:
                total += hi - lo; hi -= 1
            else:
                lo += 1
    return total


def main() -> None:
    for nums in ([2, 2, 3, 4], [4, 2, 3, 4], [1, 1, 2], [0, 1, 1, 1], [5, 5, 5, 5], [7, 1], []):
        print(f"triangles in {nums}: {solve(nums)}")
    sample = [3, 6, 2, 9, 4, 4, 1, 8]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"sort+bisect agrees: {sort_and_bisect(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
