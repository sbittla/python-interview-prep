"""
Exercise 007 — Maximum Subarray Sum (with its range)        [Tier: ★ Core]
Chapter 45 · Arrays and strings · Intermediate · Pattern: Kadane's running best · Target time: 15 min

Problem
-------
Given a non-empty list of integers, find the contiguous, non-empty slice with the
largest sum. `solve` returns that sum. `best_range` returns (start, end), inclusive
indices of one such slice; among all optimal slices pick the one with the smallest
start, and for that start the smallest end.
(Resembles the well-known "Maximum Subarray" problem.)

Examples
--------
>>> solve([-2, 1, -3, 4, -1, 2, 1, -5, 4])
6
>>> best_range([-2, 1, -3, 4, -1, 2, 1, -5, 4])
(3, 6)
>>> solve([-3, -1, -2])
-1

Constraints
-----------
- 1 <= len(nums) <= 10^5
- -10^4 <= nums[i] <= 10^4

Hidden edge cases
-----------------
- All negative: the answer is the largest single element, NOT 0 (the slice is non-empty).
- Zeros create ties: [0, 0, 1] has optimal slices (0, 2), (1, 2), (2, 2); the tie rule
  picks (0, 2).
- A single element.

Hints
-----
1. Let best_ending_here be the best sum of a slice that ENDS at index i. How does it
   relate to the value at i - 1?
2. Either extend the previous slice or start fresh at i — whichever is larger.

Approach ladder
---------------
1. Brute force — every (i, j) with a running sum. O(n^2) time, O(1) space.
2. Divide and conquer — best of left half, right half, and the best slice crossing the
   middle. O(n log n) time, O(log n) stack. A good follow-up discussion, not the target.
3. Optimal — Kadane: cur = max(x, cur + x); best = max(best, cur). O(n) time, O(1)
   space. We move up because each index needs only the best slice ending just before it.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Maximum product subarray (track both max and min because negatives flip signs).
- Circular array: max(kadane, total - min_subarray), careful when everything is negative.
- Maximum sum rectangle in a 2-D matrix (Kadane over column-pair compressions, O(r^2 c)).

Common wrong answers
--------------------
- Initialising best = 0, which returns 0 for an all-negative input.
- Resetting cur to 0 BEFORE adding x, which loses the single-element answer.
- Tracking the range but updating `start` when cur + x == x, breaking the tie rule
  (reset only when the previous running sum is strictly negative).
"""
from __future__ import annotations


def brute_force_range(nums: list[int]) -> tuple[int, int, int]:
    """Every (i, j); returns (sum, start, end) using the tie rule."""
    best = (nums[0], 0, 0)
    for i in range(len(nums)):
        total = 0
        for j in range(i, len(nums)):
            total += nums[j]
            if total > best[0]:
                best = (total, i, j)
    return best


def brute_force(nums: list[int]) -> int:
    return brute_force_range(nums)[0]


def best_range(nums: list[int]) -> tuple[int, int]:
    """Kadane with indices; restart only when the running sum is strictly negative."""
    best, best_l, best_r = nums[0], 0, 0
    cur, cur_l = nums[0], 0
    for i in range(1, len(nums)):
        if cur < 0:
            cur, cur_l = nums[i], i
        else:
            cur += nums[i]
        if cur > best:
            best, best_l, best_r = cur, cur_l, i
    return best_l, best_r


def solve(nums: list[int]) -> int:
    """Kadane's algorithm."""
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best


# Minimal interview version
def minimal(nums):
    best = cur = float("-inf")
    for x in nums:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best


def main() -> None:
    cases = [[-2, 1, -3, 4, -1, 2, 1, -5, 4], [-3, -1, -2], [5], [0, 0, 1], [5, -9, 5], [1, 2, -1, 3]]
    for nums in cases:
        print(f"{nums} -> sum {solve(nums)}, range {best_range(nums)}")
    print(f"brute force agrees: {all(brute_force_range(c)[1:] == best_range(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
