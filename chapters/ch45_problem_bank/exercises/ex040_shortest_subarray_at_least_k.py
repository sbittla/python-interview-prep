"""
Exercise 040 — Shortest Slice With Sum at Least k (Negatives Allowed)  [Tier: ◆ Extended]
Chapter 45 · Sliding window · Advanced · Pattern: Monotonic deque over prefix sums · Target time: 35 min

Problem
-------
Given a list of integers that may include negatives and an integer k >= 1, return the
length of the shortest non-empty contiguous slice whose sum is at least k, or -1 if
none exists. (Resembles the well-known "Shortest Subarray with Sum at Least K".)
Contrast with exercise 037: there all values were positive and a plain window worked.
See also: Chapter 12 ex09 (sliding window maximum) for the monotonic deque itself.

Examples
--------
>>> solve([1], 1)
1
>>> solve([1, 2], 4)
-1
>>> solve([2, -1, 2], 3)
3

Constraints
-----------
- 0 <= len(nums) <= 10^5
- -10^5 <= nums[i] <= 10^5, 1 <= k <= 10^9

Hidden edge cases
-----------------
- A large negative value in the middle ([84, -37, 32, 40, 95], k=167): the plain
  window gives the wrong answer.
- A single element >= k: answer 1.
- All negative: -1.
- Empty list: -1.

Hints
-----
1. With prefix sums P, you want the largest i < j with P[j] - P[i] >= k.
2. If i1 < i2 and P[i1] >= P[i2], then i1 is never a better start than i2: drop it.
   The surviving starts have increasing prefix sums — a monotonic deque.
3. Once a start i is used by some j, later j only give longer slices from i: pop it.

Follow-ups
----------
- Return the slice bounds.
- Longest slice with sum at most k (prefix sums + a different monotone structure).

Common wrong answers
--------------------
- Using exercise 037's window: correct only for non-negative values.
- Popping the back with > instead of >= (keeps a useless equal start; still correct but
  worth explaining) or forgetting the back-pop entirely (breaks the O(n) bound and the
  front-pop logic).
- Forgetting the prefix value P[0] = 0, which misses slices starting at index 0.
"""
from __future__ import annotations

from collections import deque


def _prefix(nums: list[int]) -> list[int]:
    pre = [0]
    for x in nums:
        pre.append(pre[-1] + x)
    return pre


def brute_force(nums: list[int], k: int) -> int:
    raise NotImplementedError("TODO")


def wrong_plain_window(nums: list[int], k: int) -> int:
    """Exercise 037's window. Wrong when negatives are present."""
    raise NotImplementedError("TODO")


def solve(nums: list[int], k: int) -> int:
    """Monotonic deque of prefix indices (increasing prefix sums)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums, k):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums, k in (([1], 1), ([1, 2], 4), ([2, -1, 2], 3), ([84, -37, 32, 40, 95], 167),
                    ([-1, -2], 1), ([], 1), ([1, -5, 3, 3], 6)):
        print(f"k={k} nums={nums} -> {solve(nums, k)}")
    tricky = [84, -37, 32, 40, 95]
    print(f"plain window on {tricky}, k=167: {wrong_plain_window(tricky, 167)} (correct: {solve(tricky, 167)})")
    sample = [3, -4, 5, -1, 2, -6, 7, 1, -2, 4]
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(1, 15))}")
    print(f"minimal version: {minimal(sample, 8)}")


if __name__ == "__main__":
    main()
