"""
Exercise 032 — Shortest Slice to Remove to Leave a Sorted List  [Tier: ◆ Extended]
Chapter 45 · Two pointers · Advanced · Pattern: Sorted prefix + sorted suffix, stitch with two pointers · Target time: 30 min

Problem
-------
Given a list of integers, remove exactly one contiguous slice (possibly empty) so that
the remaining elements, kept in order, form a non-decreasing list. Return the minimum
length of the slice you must remove. (Resembles the well-known "Shortest Subarray to be
Removed to Make Array Sorted" problem.)

Examples
--------
>>> solve([1, 2, 3, 10, 4, 2, 3, 5])
3
>>> solve([5, 4, 3, 2, 1])
4
>>> solve([1, 2, 3])
0

Constraints
-----------
- 0 <= len(arr) <= 10^5
- -10^9 <= arr[i] <= 10^9

Hidden edge cases
-----------------
- Already sorted (including empty and single-element lists): 0.
- Strictly decreasing: keep any one element, remove n - 1.
- Equal neighbours are fine (non-decreasing, not strictly increasing).
- The best removal may be a pure prefix or a pure suffix.

Hints
-----
1. Whatever survives is "some prefix + some suffix". Both must already be sorted, so
   they live inside the longest sorted prefix and the longest sorted suffix.
2. For each prefix end i, the suffix must start at the first j with arr[j] >= arr[i].
   As i moves right, that j never moves left.

Approach ladder
---------------
1. Brute force — try every slice (i, j), check that the rest is sorted. O(n^3) time
   (O(n^2) slices * O(n) check).
2. Prefix/suffix flags — precompute which prefixes and suffixes are sorted, then try
   every (i, j) pair in O(1) each. O(n^2) time, O(n) space.
3. Optimal — find the longest sorted prefix [0..left] and suffix [right..n-1]. Start
   with "remove everything after left" or "remove everything before right", then for
   each i in the prefix advance j (monotonically) until arr[j] >= arr[i]; the candidate
   is j - i - 1. O(n) time, O(1) space.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Return the slice bounds, not just its length.
- Allow removing up to two slices (harder; think DP over states).
- Strictly increasing instead of non-decreasing: change >= to >.

Common wrong answers
--------------------
- Returning n - (longest non-decreasing run): the kept part need not be contiguous.
- Answering n - LIS: you may remove only ONE contiguous slice.
- Forgetting the pure-prefix / pure-suffix candidates.
- Restarting j for every i, which makes it O(n^2).
"""
from __future__ import annotations


def _is_sorted(xs: list[int]) -> bool:
    return all(x <= y for x, y in zip(xs, xs[1:]))


def brute_force(arr: list[int]) -> int:
    """Try every slice arr[i:j]; O(n^3)."""
    n = len(arr)
    return min(j - i for i in range(n + 1) for j in range(i, n + 1) if _is_sorted(arr[:i] + arr[j:]))


def with_flags(arr: list[int]) -> int:
    """O(n^2): precomputed sorted-prefix/suffix flags, test every (i, j)."""
    n = len(arr)
    pre = [True] * (n + 1)              # pre[i]: arr[:i] is sorted
    for i in range(2, n + 1):
        pre[i] = pre[i - 1] and arr[i - 2] <= arr[i - 1]
    suf = [True] * (n + 1)              # suf[j]: arr[j:] is sorted
    for j in range(n - 2, -1, -1):
        suf[j] = suf[j + 1] and arr[j] <= arr[j + 1]
    best = n
    for i in range(n + 1):
        for j in range(i, n + 1):
            if pre[i] and suf[j] and (i == 0 or j == n or arr[i - 1] <= arr[j]):
                best = min(best, j - i)
    return best


def solve(arr: list[int]) -> int:
    """Longest sorted prefix and suffix, stitched with a monotone second pointer."""
    n = len(arr)
    left = 0
    while left + 1 < n and arr[left] <= arr[left + 1]:
        left += 1
    if left >= n - 1:
        return 0                          # already sorted
    right = n - 1
    while right > 0 and arr[right - 1] <= arr[right]:
        right -= 1
    best = min(n - left - 1, right)       # keep only the prefix, or only the suffix
    j = right
    for i in range(left + 1):
        while j < n and arr[j] < arr[i]:
            j += 1
        best = min(best, j - i - 1)
    return best


# Minimal interview version
def minimal(arr):
    n, l = len(arr), 0
    while l + 1 < n and arr[l] <= arr[l + 1]:
        l += 1
    if l >= n - 1:
        return 0
    r = n - 1
    while arr[r - 1] <= arr[r]:
        r -= 1
    best, j = min(n - l - 1, r), r
    for i in range(l + 1):
        while j < n and arr[j] < arr[i]:
            j += 1
        best = min(best, j - i - 1)
    return best


def main() -> None:
    for arr in ([1, 2, 3, 10, 4, 2, 3, 5], [5, 4, 3, 2, 1], [1, 2, 3], [], [7],
                [1, 2, 3, 3, 0, 3], [10, 1, 2, 3], [1, 2, 3, 0]):
        print(f"shortest removal for {arr}: {solve(arr)}")
    sample = [2, 6, 3, 9, 1, 4, 5, 8]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"prefix/suffix flags agree: {with_flags(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
