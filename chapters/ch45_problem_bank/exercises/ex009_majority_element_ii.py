"""
Exercise 009 — Elements Above One Third                     [Tier: ◆ Extended]
Chapter 45 · Arrays and strings · Intermediate · Pattern: Boyer-Moore voting · Target time: 20 min

Problem
-------
Return, in ascending order, every value that appears strictly more than len(nums) // 3
times in `nums`. The optimal answer uses O(1) extra space and two passes.
(Resembles the well-known "Majority Element II" problem; the classic "> n/2" version
is the one-candidate special case.)

Examples
--------
>>> solve([3, 2, 3])
[3]
>>> solve([1, 2])
[1, 2]
>>> solve([1, 1, 1, 3, 3, 2, 2, 2])
[1, 2]

Constraints
-----------
- 0 <= len(nums) <= 5 * 10^4
- Values are arbitrary integers (negative allowed).

Hidden edge cases
-----------------
- At most TWO values can exceed n/3 — never return three.
- The voting pass produces candidates, not answers: [1, 2, 3] leaves candidates that
  each appear once, which is not > 1. A verification pass is mandatory.
- Empty list returns []. Exactly n/3 occurrences (e.g. [1, 2, 3] with n = 3) is NOT enough.
- Both candidates may be equal to a sentinel like 0 if you initialise them carelessly.

Hints
-----
1. Removing three DIFFERENT values at once cannot stop a > n/3 value from staying
   above n/3 of what remains.
2. Keep two candidates and two counters; a new value either matches a candidate,
   fills an empty slot, or decrements both counters (the "remove three" step).

Follow-ups
----------
- Generalise to > n/k with k-1 candidates (the Misra-Gries summary), O(nk) time, O(k) space.
- One-pass streaming version that reports approximate heavy hitters.
- The > n/2 case with a single candidate (verify unless a majority is guaranteed).

Common wrong answers
--------------------
- Skipping the verification pass.
- Checking `count == 0` BEFORE checking whether the value matches the other candidate,
  which can put the same value in both slots.
- Using `>= n / 3` or float division instead of `> n // 3`.
"""
from __future__ import annotations

from collections import Counter


def brute_force(nums: list[int]) -> list[int]:
    raise NotImplementedError("TODO")


def with_counter(nums: list[int]) -> list[int]:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[int]:
    """Two-candidate Boyer-Moore vote, then verify."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [[3, 2, 3], [1, 2], [1, 1, 1, 3, 3, 2, 2, 2], [1, 2, 3], [], [0, 0, 0],
             [2, 2, 1, 1, 1, 2, 2], [-1, -1, 5, 6, 7]]
    for nums in cases:
        print(f"{nums} -> {solve(nums)}")
    print(f"brute force agrees: {all(brute_force(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
