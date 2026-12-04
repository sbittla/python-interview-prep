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
    raise NotImplementedError("TODO")


def sort_and_bisect(nums: list[int], target: int) -> int:
    """Fix i < j, binary-search the third value among positions after j."""
    raise NotImplementedError("TODO")


def solve(nums: list[int], target: int) -> int:
    """Sort, fix the smallest element, two pointers over the rest."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums, target):
    raise NotImplementedError("TODO")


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
