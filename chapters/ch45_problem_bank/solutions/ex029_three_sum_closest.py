"""
Exercise 029 — Three Sum Closest to a Target                 [Tier: ★ Core]
Chapter 45 · Two pointers · Intermediate · Pattern: Sort + fix one + opposite-end pointers · Target time: 20 min

Problem
-------
Given a list of at least three integers and an integer `target`, choose three elements
at distinct positions whose sum is as close as possible to `target`, and return that
sum. If two sums are equally close (one below, one above), return the smaller one.
(Resembles the well-known "3Sum Closest" problem.)
See also: Chapter 10 ex01 (three sum to exactly zero). The twist here is that no exact
match may exist, so you track the best distance and need a deterministic tie-break.

Examples
--------
>>> solve([-1, 2, 1, -4], 1)
2
>>> solve([0, 0, 0], 1)
0
>>> solve([1, 2, 4, 8], 10)
11

Constraints
-----------
- 3 <= len(nums) <= 1000
- -10^4 <= nums[i], target <= 10^4

Hidden edge cases
-----------------
- An exact hit: return `target` immediately.
- A tie such as target 10 with best sums 9 and 11: the answer is 9.
- Duplicates (several equal values) and all-negative inputs.
- Exactly three elements: the only sum.

Hints
-----
1. After sorting, fix the smallest element of the triple, then look for the pair sum
   closest to `target - nums[i]` among the elements to its right.
2. If the current sum is too small, only moving the left pointer can increase it.

Approach ladder
---------------
1. Brute force — every triple. O(n^3) time, O(1) space. Fine for n ~ 100, too slow
   for 1000.
2. Sort + binary search — fix two, binary-search the third (check both neighbours of the
   insertion point). O(n^2 log n).
3. Optimal — sort, fix i, move lo/hi inward. For each i the scan visits both the
   largest pair sum below the goal and the smallest one above it, so no candidate is
   lost. O(n^2) time, O(1) extra space (besides the sort).

Complexity
----------
Optimal: O(n^2) time, O(1) extra space (O(n) if the sort copies).

Follow-ups
----------
- Return the triple itself, not just the sum.
- Count triples with sum strictly less than `target` (same scan; add hi - lo at once).
- k-sum closest: recursion down to the two-pointer base case.

Common wrong answers
--------------------
- Moving both pointers after each step (skips valid pairs).
- Initialising the best with 0 or a huge constant that breaks the tie-break; start
  from a real triple's sum.
- Ignoring the tie rule, so the answer depends on the visiting order.
"""
from __future__ import annotations

from bisect import bisect_left
from itertools import combinations


def _better(candidate: int, best: int, target: int) -> bool:
    """Closer wins; on equal distance the smaller sum wins."""
    return (abs(candidate - target), candidate) < (abs(best - target), best)


def brute_force(nums: list[int], target: int) -> int:
    return min((sum(c) for c in combinations(nums, 3)), key=lambda s: (abs(s - target), s))


def sort_and_bisect(nums: list[int], target: int) -> int:
    """Fix i < j, binary-search the third value among positions after j."""
    a = sorted(nums)
    best = a[0] + a[1] + a[2]
    for i in range(len(a) - 2):
        for j in range(i + 1, len(a) - 1):
            want = target - a[i] - a[j]
            k = bisect_left(a, want, j + 1)
            for kk in (k - 1, k):
                if j < kk < len(a):
                    s = a[i] + a[j] + a[kk]
                    if _better(s, best, target):
                        best = s
    return best


def solve(nums: list[int], target: int) -> int:
    """Sort, fix the smallest element, two pointers over the rest."""
    a = sorted(nums)
    best = a[0] + a[1] + a[2]
    for i in range(len(a) - 2):
        if i and a[i] == a[i - 1]:
            continue                      # same first value gives the same pair sums
        lo, hi = i + 1, len(a) - 1
        while lo < hi:
            s = a[i] + a[lo] + a[hi]
            if s == target:
                return s
            if _better(s, best, target):
                best = s
            if s < target:
                lo += 1
            else:
                hi -= 1
    return best


# Minimal interview version
def minimal(nums, target):
    a, best = sorted(nums), None
    for i in range(len(a) - 2):
        lo, hi = i + 1, len(a) - 1
        while lo < hi:
            s = a[i] + a[lo] + a[hi]
            if best is None or (abs(s - target), s) < (abs(best - target), best):
                best = s
            if s < target:
                lo += 1
            elif s > target:
                hi -= 1
            else:
                return s
    return best


def main() -> None:
    for nums, target in (([-1, 2, 1, -4], 1), ([0, 0, 0], 1), ([1, 2, 4, 8], 10),
                         ([1, 1, 1, 0], -100), ([4, 5, 6, 2], 10), ([-5, -4, -3, -2], -6)):
        print(f"closest to {target} in {nums}: {solve(nums, target)}")
    sample = [3, -2, 7, 0, 5, -8, 1]
    print(f"brute force agrees: {brute_force(sample, 4) == solve(sample, 4)}")
    print(f"sort+bisect agrees: {sort_and_bisect(sample, 4) == solve(sample, 4)}")
    print(f"minimal version: {minimal(sample, 4)}")


if __name__ == "__main__":
    main()
