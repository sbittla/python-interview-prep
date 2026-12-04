"""
Exercise 037 — Shortest Run Reaching a Target Sum            [Tier: ★ Core]
Chapter 45 · Sliding window · Intermediate · Pattern: Shrinking window (shortest valid) · Target time: 15 min

Problem
-------
Given a list of POSITIVE integers and a positive integer `target`, return the length of
the shortest contiguous slice whose sum is at least `target`, or 0 if no slice reaches
it. (Resembles the well-known "Minimum Size Subarray Sum" problem.)

Examples
--------
>>> solve(7, [2, 3, 1, 2, 4, 3])
2
>>> solve(4, [1, 4, 4])
1
>>> solve(11, [1, 1, 1, 1, 1])
0

Constraints
-----------
- 0 <= len(nums) <= 10^5, 1 <= nums[i] <= 10^4
- 1 <= target <= 10^9

Hidden edge cases
-----------------
- No slice reaches the target (total sum too small): 0, not len(nums) or infinity.
- A single element already reaches the target: 1.
- Only the whole list works: len(nums).
- Empty list: 0.

Hints
-----
1. Positivity is the key: extending a window only increases its sum, shrinking only
   decreases it.
2. Each time the window is valid, record its length and shrink from the left.

Approach ladder
---------------
1. Brute force — every start, extend until the sum reaches the target. O(n^2) time.
2. Prefix sums + binary search — prefix sums are strictly increasing, so for each start
   bisect for the first end with pre[end] >= pre[start] + target. O(n log n) time,
   O(n) space. Also the version that survives if you must answer for many targets.
3. Optimal — shrinking window: add on the right, then while the sum reaches the
   target, record and drop the left element. O(n) time, O(1) space.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Negative numbers allowed: the window breaks; see exercise 040 (monotonic deque).
- Count slices with sum >= target (for each right end, add left).

Common wrong answers
--------------------
- Using `if` instead of `while` when shrinking: misses shorter windows.
- Returning the sentinel (n + 1 or inf) when nothing is found.
- Applying the window to inputs with zeros or negatives without re-checking the argument.
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(target: int, nums: list[int]) -> int:
    best = 0
    for i in range(len(nums)):
        total = 0
        for j in range(i, len(nums)):
            total += nums[j]
            if total >= target:
                if not best or j - i + 1 < best:
                    best = j - i + 1
                break
    return best


def prefix_bisect(target: int, nums: list[int]) -> int:
    pre = [0]
    for x in nums:
        pre.append(pre[-1] + x)
    best = 0
    for start in range(len(nums)):
        end = bisect_left(pre, pre[start] + target, start + 1)
        if end <= len(nums) and (not best or end - start < best):
            best = end - start
    return best


def solve(target: int, nums: list[int]) -> int:
    """Shrinking window over positive numbers."""
    best = len(nums) + 1
    left = total = 0
    for right, x in enumerate(nums):
        total += x
        while total >= target:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return best if best <= len(nums) else 0


# Minimal interview version
def minimal(target, nums):
    best, left, s = float("inf"), 0, 0
    for right, x in enumerate(nums):
        s += x
        while s >= target:
            best = min(best, right - left + 1)
            s -= nums[left]; left += 1
    return 0 if best == float("inf") else best


def main() -> None:
    for target, nums in ((7, [2, 3, 1, 2, 4, 3]), (4, [1, 4, 4]), (11, [1, 1, 1, 1, 1]),
                         (15, [1, 2, 3, 4, 5]), (3, [5]), (1, [])):
        print(f"target={target} nums={nums} -> {solve(target, nums)}")
    sample = [4, 1, 1, 3, 2, 7, 1, 1, 5]
    print(f"brute force agrees: {all(brute_force(t, sample) == solve(t, sample) for t in range(1, 30))}")
    print(f"prefix+bisect agrees: {all(prefix_bisect(t, sample) == solve(t, sample) for t in range(1, 30))}")
    print(f"minimal version: {minimal(9, sample)}")


if __name__ == "__main__":
    main()
