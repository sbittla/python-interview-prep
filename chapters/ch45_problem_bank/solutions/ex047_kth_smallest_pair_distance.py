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

Approach ladder
---------------
1. Brute force — list all distances, sort, index. O(n^2 log n) time, O(n^2) space:
   5 * 10^7 distances at n = 10^4 — too much memory.
2. Heap of candidates — after sorting, the smallest distance for each i is with i + 1;
   pop k times, pushing (i, j + 1). O((n + k) log n): k can be ~5 * 10^7.
3. Optimal — sort, then binary search d in [0, max - min] with an O(n) two-pointer
   count. O(n log n + n log W) time, O(1) extra space.

Complexity
----------
Optimal: O(n log n + n log W) time where W = max - min; O(1) extra space.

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
    return sorted(abs(a - b) for a, b in combinations(nums, 2))[k - 1]


def heap_version(nums: list[int], k: int) -> int:
    a = sorted(nums)
    heap = [(a[i + 1] - a[i], i, i + 1) for i in range(len(a) - 1)]
    heapq.heapify(heap)
    for _ in range(k - 1):
        _, i, j = heapq.heappop(heap)
        if j + 1 < len(a):
            heapq.heappush(heap, (a[j + 1] - a[i], i, j + 1))
    return heap[0][0]


def count_within(a: list[int], d: int) -> int:
    """Pairs in sorted `a` with distance <= d (two pointers, O(n))."""
    count = left = 0
    for right, x in enumerate(a):
        while x - a[left] > d:
            left += 1
        count += right - left
    return count


def solve(nums: list[int], k: int) -> int:
    """Smallest d with count_within(d) >= k."""
    a = sorted(nums)
    lo, hi = 0, a[-1] - a[0]
    while lo < hi:
        mid = (lo + hi) // 2
        if count_within(a, mid) >= k:
            hi = mid
        else:
            lo = mid + 1
    return lo


# Minimal interview version
def minimal(nums, k):
    a = sorted(nums)

    def enough(d):
        c = l = 0
        for r, x in enumerate(a):
            while x - a[l] > d:
                l += 1
            c += r - l
        return c >= k

    lo, hi = 0, a[-1] - a[0]
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if enough(mid) else (mid + 1, hi)
    return lo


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
