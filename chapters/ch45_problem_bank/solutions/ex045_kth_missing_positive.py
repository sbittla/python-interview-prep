"""
Exercise 045 — The k-th Missing Positive Integer             [Tier: ◆ Extended]
Chapter 45 · Binary search · Intermediate · Pattern: Binary search on a derived monotone count · Target time: 20 min

Problem
-------
`arr` is a strictly increasing list of positive integers. Consider the positive
integers 1, 2, 3, ... that do NOT appear in `arr`. Return the k-th of them (1-based).
(Resembles the well-known "Kth Missing Positive Number" problem.)

Examples
--------
>>> solve([2, 3, 4, 7, 11], 5)
9
>>> solve([1, 2, 3, 4], 2)
6
>>> solve([], 3)
3

Constraints
-----------
- 0 <= len(arr) <= 10^5, 1 <= arr[i] <= 10^9, strictly increasing
- 1 <= k <= 10^9

Hidden edge cases
-----------------
- Empty list: the answer is k.
- No gaps at all (arr = [1..n]): the answer is n + k.
- The k-th missing number lies before arr[0] (k < arr[0]).
- k larger than every gap inside the list: the answer is past the end.

Hints
-----
1. How many positives are missing before arr[i]? Exactly arr[i] - (i + 1).
2. That count never decreases with i, so binary-search for the first index i where it
   reaches k. With i elements of arr below the answer, the answer is i + k.

Approach ladder
---------------
1. Brute force — walk 1, 2, 3, ... skipping members of arr. O(n + k) time: 10^9 steps
   in the worst case.
2. Linear over arr — for each element, if arr[i] - (i + 1) >= k, answer i + k; else
   continue. O(n) time, O(1) space.
3. Optimal — binary search for the first index whose missing count is >= k.
   O(log n) time, O(1) space.

Complexity
----------
Optimal: O(log n) time, O(1) space.

Follow-ups
----------
- Answer many k queries: same search per query, O(log n) each.
- arr not sorted: sort first, or use a set when values are small.
- k-th missing number inside a range [lo, hi] instead of from 1.

Common wrong answers
--------------------
- Returning arr[i] + something instead of i + k (off by the gap structure).
- Using arr[i] - i (forgetting the + 1 for 1-based positives).
- Simulating up to k without noticing k may be 10^9.
"""
from __future__ import annotations

from bisect import bisect_left


def brute_force(arr: list[int], k: int) -> int:
    present = set(arr)
    v = 0
    while k:
        v += 1
        if v not in present:
            k -= 1
    return v


def linear(arr: list[int], k: int) -> int:
    for i, a in enumerate(arr):
        if a - (i + 1) >= k:
            return i + k
    return len(arr) + k


def solve(arr: list[int], k: int) -> int:
    """First index i with arr[i] - (i + 1) >= k; the answer is i + k."""
    lo, hi = 0, len(arr)
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] - (mid + 1) >= k:
            hi = mid
        else:
            lo = mid + 1
    return lo + k


# Minimal interview version (bisect's key= needs Python 3.10+)
def minimal(arr, k):
    return k + bisect_left(range(len(arr)), k, key=lambda i: arr[i] - i - 1)


def main() -> None:
    for arr, k in (([2, 3, 4, 7, 11], 5), ([1, 2, 3, 4], 2), ([], 3), ([5, 6], 4),
                   ([5, 6], 5), ([2], 1), ([1, 10**9], 10**9 - 2)):
        print(f"missing #{k} for {arr}: {solve(arr, k)}")
    sample = [3, 4, 9, 10, 11, 15, 20]
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(1, 30))}")
    print(f"linear scan agrees: {all(linear(sample, k) == solve(sample, k) for k in range(1, 30))}")
    print(f"minimal version: {minimal(sample, 7)}")


if __name__ == "__main__":
    main()
