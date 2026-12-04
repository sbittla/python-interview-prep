"""
Exercise 025 — Squares of a Sorted Array                    [Tier: ★ Core]
Chapter 45 · Two pointers · Beginner · Pattern: Opposite-end pointers, fill from the back · Target time: 10 min

Problem
-------
You are given a list of integers sorted in non-decreasing order; some may be negative.
Return a new list holding the square of every element, also sorted in non-decreasing
order. Aim for a single linear pass. (Resembles the well-known "Squares of a Sorted
Array" problem.)

Examples
--------
>>> solve([-4, -1, 0, 3, 10])
[0, 1, 9, 16, 100]
>>> solve([-7, -3, 2, 3, 11])
[4, 9, 9, 49, 121]
>>> solve([])
[]

Constraints
-----------
- 0 <= len(nums) <= 10^5
- -10^4 <= nums[i] <= 10^4, sorted non-decreasing.

Hidden edge cases
-----------------
- All negatives: the output is the input reversed and squared.
- All non-negatives: squaring keeps the order.
- Equal magnitudes on both sides (-3 and 3) must both appear.
- Empty input returns an empty list.

Hints
-----
1. The largest square is always at one of the two ends of the input. Why?
2. Fill the answer from the last slot backwards.

Approach ladder
---------------
1. Brute force — square everything, then sort. O(n log n) time, O(n) space. Correct,
   but it ignores the fact that the input is already sorted.
2. Find the split — locate the first non-negative value, then merge the two runs
   (negatives read right-to-left, non-negatives left-to-right). O(n) time, but the
   split search and the merge's boundary checks are fiddly.
3. Optimal — two pointers at the ends; the bigger absolute value goes into the
   rightmost empty slot. O(n) time, O(n) output space, no split search. We move up
   because it has no special cases for "all negative" or "all positive".

Complexity
----------
Optimal: O(n) time, O(n) space for the output (O(1) besides it).

Follow-ups
----------
- Apply any convex function f(x) = a*x^2 + b*x + c with a > 0 (the extremes are still at
  the ends; for a < 0 fill from the front instead).
- Return the number of distinct squares without building the list.

Common wrong answers
--------------------
- Filling from the front: the smallest square sits somewhere in the middle, not at an end.
- Comparing nums[lo] < nums[hi] instead of their absolute values.
- Using `while lo < hi`, which drops the last remaining element.
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> list[int]:
    """Square, then sort: O(n log n)."""
    return sorted(x * x for x in nums)


def split_and_merge(nums: list[int]) -> list[int]:
    """Find the first non-negative value, then merge the two sorted runs outward."""
    right = 0
    while right < len(nums) and nums[right] < 0:
        right += 1
    left = right - 1
    out = []
    while left >= 0 or right < len(nums):
        if right >= len(nums) or (left >= 0 and -nums[left] < nums[right]):
            out.append(nums[left] ** 2)
            left -= 1
        else:
            out.append(nums[right] ** 2)
            right += 1
    return out


def solve(nums: list[int]) -> list[int]:
    """Two pointers at the ends; place the larger square in the last free slot."""
    out = [0] * len(nums)
    lo, hi = 0, len(nums) - 1
    for write in range(len(nums) - 1, -1, -1):
        if abs(nums[lo]) > abs(nums[hi]):
            out[write] = nums[lo] * nums[lo]
            lo += 1
        else:
            out[write] = nums[hi] * nums[hi]
            hi -= 1
    return out


# Minimal interview version
def minimal(nums):
    out, lo, hi = [], 0, len(nums) - 1
    while lo <= hi:
        if abs(nums[lo]) > abs(nums[hi]):
            out.append(nums[lo] ** 2); lo += 1
        else:
            out.append(nums[hi] ** 2); hi -= 1
    return out[::-1]


def main() -> None:
    for nums in ([-4, -1, 0, 3, 10], [-7, -3, 2, 3, 11], [-5, -3, -1], [0, 2, 4], [-3, 3], [7], []):
        print(f"squares {nums} -> {solve(nums)}")
    sample = [-9, -2, -2, 0, 1, 5]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"split-and-merge agrees: {split_and_merge(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
