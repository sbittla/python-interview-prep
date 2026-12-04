"""
Exercise 035 — Longest Run of Ones With k Flips              [Tier: ★ Core]
Chapter 45 · Sliding window · Intermediate · Pattern: Variable window with a budget · Target time: 20 min

Problem
-------
Given a list of 0s and 1s and an integer k >= 0, you may turn at most k zeros into
ones. Return the length of the longest contiguous block of ones you can produce.
(Resembles the well-known "Max Consecutive Ones III" problem.)

Examples
--------
>>> solve([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2)
6
>>> solve([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3)
10
>>> solve([0, 0, 0], 0)
0

Constraints
-----------
- 0 <= len(bits) <= 10^5, bits[i] in {0, 1}
- 0 <= k <= len(bits)

Hidden edge cases
-----------------
- k == 0: the answer is the longest existing run of ones.
- k >= number of zeros: the whole list.
- All zeros: min(k, n).
- Empty list: 0.

Hints
-----
1. Rephrase: find the longest window containing at most k zeros.
2. Grow the right edge; when the window holds k + 1 zeros, move the left edge until it
   holds k again.

Approach ladder
---------------
1. Brute force — for each start, extend until the (k+1)-th zero. O(n^2) time.
2. Prefix zeros + binary search — for each right end, bisect for the leftmost start
   with at most k zeros. O(n log n) time, O(n) space.
3. Optimal — shrinking sliding window with a zero counter. Each index enters and leaves
   once: O(n) time, O(1) space.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Return the positions to flip.
- Stream version: bits arrive one at a time and k is small — keep a deque of the last
  k + 1 zero positions.
- "Non-shrinking window" trick: move left by at most one per step; the window size never
  decreases, so the final size is the answer.

Common wrong answers
--------------------
- Using `if` instead of `while` when shrinking (only correct with the non-shrinking
  trick, and then you must not read the window size as "current valid length").
- Counting ones instead of zeros against the budget.
- Resetting the window to empty at each excess zero, which loses overlapping windows.
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(bits: list[int], k: int) -> int:
    best = 0
    for i in range(len(bits)):
        zeros = 0
        for j in range(i, len(bits)):
            zeros += bits[j] == 0
            if zeros > k:
                break
            best = max(best, j - i + 1)
    return best


def prefix_bisect(bits: list[int], k: int) -> int:
    """pre[i] = zeros in bits[:i] is non-decreasing: bisect for the leftmost valid start."""
    pre = [0]
    for b in bits:
        pre.append(pre[-1] + (b == 0))
    best = 0
    for r in range(1, len(bits) + 1):
        lo = bisect_left(pre, pre[r] - k, 0, r)    # smallest l with pre[r] - pre[l] <= k
        best = max(best, r - lo)
    return best


def solve(bits: list[int], k: int) -> int:
    """Longest window holding at most k zeros."""
    left = zeros = best = 0
    for right, b in enumerate(bits):
        zeros += b == 0
        while zeros > k:
            zeros -= bits[left] == 0
            left += 1
        best = max(best, right - left + 1)
    return best


# Minimal interview version (non-shrinking window)
def minimal(bits, k):
    left = 0
    for b in bits:
        k -= b == 0
        if k < 0:
            k += bits[left] == 0
            left += 1
    return len(bits) - left


def main() -> None:
    for bits, k in (([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2),
                    ([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3),
                    ([0, 0, 0], 0), ([0, 0, 0], 2), ([1, 0, 1], 0), ([1, 0, 1], 5), ([], 1)):
        print(f"k={k} bits={bits} -> {solve(bits, k)}")
    sample = [1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1]
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"prefix+bisect agrees: {all(prefix_bisect(sample, k) == solve(sample, k) for k in range(5))}")
    print(f"minimal (non-shrinking) version: {minimal(sample, 2)}")


if __name__ == "__main__":
    main()
