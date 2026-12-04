"""
Exercise 044 — The k Values Closest to x                     [Tier: ★ Core]
Chapter 45 · Binary search · Intermediate · Pattern: Binary search for a window's left edge · Target time: 25 min

Problem
-------
Given a sorted list `arr`, an integer k (1 <= k <= len(arr)) and a value x, return the
k elements closest to x, in ascending order. Value a is closer than b if |a - x| <
|b - x|, or the distances are equal and a < b. (Resembles the well-known "Find K
Closest Elements" problem.)

Examples
--------
>>> solve([1, 2, 3, 4, 5], 4, 3)
[1, 2, 3, 4]
>>> solve([1, 2, 3, 4, 5], 4, -1)
[1, 2, 3, 4]
>>> solve([1, 1, 2, 2, 2, 2, 2, 3, 3], 3, 3)
[2, 3, 3]

Constraints
-----------
- 1 <= k <= len(arr) <= 10^4, arr sorted non-decreasing
- -10^4 <= arr[i], x <= 10^4

Hidden edge cases
-----------------
- x below arr[0] or above arr[-1]: the first or last k values.
- Ties: equal distance prefers the smaller value (the left one).
- Duplicates, including duplicates exactly at x.
- k == len(arr): the whole list.

Hints
-----
1. The answer is always a contiguous window arr[i:i + k].
2. Compare the two candidates that a window starting at mid would trade: arr[mid] (it
   would keep) and arr[mid + k] (it would exclude). If x - arr[mid] > arr[mid + k] - x,
   the window must start later.

Approach ladder
---------------
1. Brute force — sort by (distance, value), take k, sort again. O(n log n) time.
2. Shrink from both ends — start with the whole list and drop the farther end until k
   remain. O(n - k) time.
3. Optimal — binary search the window start in [0, n - k] using the arr[mid] vs
   arr[mid + k] comparison. O(log(n - k) + k) time, O(1) extra space besides output.

Complexity
----------
Optimal: O(log(n - k) + k) time.

Follow-ups
----------
- Unsorted input: a max-heap of size k by (distance, value), O(n log k).
- Stream of queries on the same array: still O(log n + k) each.

Common wrong answers
--------------------
- Comparing absolute values |x - arr[mid]| > |arr[mid + k] - x|: fails when both are on
  the same side of x with duplicates.
- Searching start in [0, n - 1] and reading arr[mid + k] out of range.
- Bisecting for x, then expanding without the tie rule (returns larger values on ties).
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(arr: list[int], k: int, x: int) -> list[int]:
    return sorted(sorted(arr, key=lambda a: (abs(a - x), a))[:k])


def shrink_ends(arr: list[int], k: int, x: int) -> list[int]:
    lo, hi = 0, len(arr) - 1
    while hi - lo + 1 > k:
        if x - arr[lo] > arr[hi] - x:
            lo += 1
        else:
            hi -= 1
    return arr[lo:hi + 1]


def solve(arr: list[int], k: int, x: int) -> list[int]:
    """Binary search the left edge of the k-window."""
    lo, hi = 0, len(arr) - k
    while lo < hi:
        mid = (lo + hi) // 2
        if x - arr[mid] > arr[mid + k] - x:
            lo = mid + 1                  # arr[mid] is strictly farther: start later
        else:
            hi = mid
    return arr[lo:lo + k]


# Minimal interview version (bisect's key= needs Python 3.10+)
def minimal(arr, k, x):
    i = bisect_left(range(len(arr) - k), True, key=lambda m: x - arr[m] <= arr[m + k] - x)
    return arr[i:i + k]


def main() -> None:
    for arr, k, x in (([1, 2, 3, 4, 5], 4, 3), ([1, 2, 3, 4, 5], 4, -1), ([1, 2, 3, 4, 5], 2, 99),
                      ([1, 1, 2, 2, 2, 2, 2, 3, 3], 3, 3), ([1, 3], 1, 2), ([0, 0, 1, 2, 3, 3, 4, 7, 7, 8], 3, 5),
                      ([4], 1, 4)):
        print(f"k={k} closest to {x} in {arr}: {solve(arr, k, x)}")
    sample = [-5, -2, -2, 0, 3, 3, 3, 8, 11, 12]
    ok = all(brute_force(sample, k, x) == solve(sample, k, x) for k in range(1, 11) for x in range(-8, 15))
    print(f"brute force agrees: {ok}")
    ok = all(shrink_ends(sample, k, x) == solve(sample, k, x) for k in range(1, 11) for x in range(-8, 15))
    print(f"shrink-from-ends agrees: {ok}")
    print(f"minimal version: {minimal(sample, 4, 4)}")


if __name__ == "__main__":
    main()
