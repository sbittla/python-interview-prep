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

Approach ladder
---------------
1. Brute force — every (i, j) pair over prefix sums. O(n^2) time.
2. Plain sliding window (WRONG here) — shrinking when the sum is large assumes that
   dropping the left element lowers the sum; a negative element breaks that.
   Implemented as `wrong_plain_window` to show the failure.
3. Optimal — monotonic deque of prefix indices with increasing prefix sums: pop from the
   front while P[j] - P[front] >= k (record the length), pop from the back while
   P[back] >= P[j], then append j. Each index is pushed and popped once: O(n) time,
   O(n) space.

Complexity
----------
Optimal: O(n) time, O(n) extra space.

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
    pre = _prefix(nums)
    best = -1
    for i in range(len(nums)):
        for j in range(i + 1, len(nums) + 1):
            if pre[j] - pre[i] >= k and (best == -1 or j - i < best):
                best = j - i
    return best


def wrong_plain_window(nums: list[int], k: int) -> int:
    """Exercise 037's window. Wrong when negatives are present."""
    best, left, total = -1, 0, 0
    for right, x in enumerate(nums):
        total += x
        while left <= right and total >= k:
            if best == -1 or right - left + 1 < best:
                best = right - left + 1
            total -= nums[left]
            left += 1
    return best


def solve(nums: list[int], k: int) -> int:
    """Monotonic deque of prefix indices (increasing prefix sums)."""
    pre = _prefix(nums)
    best = len(nums) + 1
    starts: deque[int] = deque()
    for j, pj in enumerate(pre):
        while starts and pj - pre[starts[0]] >= k:
            best = min(best, j - starts.popleft())
        while starts and pre[starts[-1]] >= pj:
            starts.pop()
        starts.append(j)
    return best if best <= len(nums) else -1


# Minimal interview version
def minimal(nums, k):
    pre, dq, best = [0], deque(), float("inf")
    for x in nums:
        pre.append(pre[-1] + x)
    for j, p in enumerate(pre):
        while dq and p - pre[dq[0]] >= k:
            best = min(best, j - dq.popleft())
        while dq and pre[dq[-1]] >= p:
            dq.pop()
        dq.append(j)
    return -1 if best == float("inf") else best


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
