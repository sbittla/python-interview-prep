"""
Exercise 064 — Total Spread of Every Subarray                [Tier: ◆ Extended]
Chapter 45 · Stacks and queues · Intermediate · Pattern: Monotonic stack contribution counting · Target time: 25 min

Problem
-------
The spread of a non-empty contiguous subarray is its maximum minus its minimum. Given a
list of integers, return the sum of the spreads of all n(n+1)/2 subarrays.
(Resembles "Sum of Subarray Ranges", which builds on "Sum of Subarray Minimums".)

Examples
--------
>>> solve([1, 2, 3])
4
>>> solve([1, 3, 3])
4
>>> solve([4, -2, -3, 4, 1])
59

Constraints
-----------
- 0 <= len(nums) <= 10^5
- -10^9 <= nums[i] <= 10^9 (Python ints do not overflow; in Java/C++ use 64-bit).

Hidden edge cases
-----------------
- Equal values: a subarray with two equal minimums must be counted once, not twice.
- Single element or all-equal list: every spread is 0.
- Empty list: 0.

Hints
-----
1. Sum of spreads = (sum of all subarray maxima) - (sum of all subarray minima). Solve
   "sum of minima" and reuse it with negated values for maxima.
2. nums[i] is the minimum of exactly left[i] * right[i] subarrays, where left[i] counts how
   far you can extend left and right[i] how far right before hitting a smaller value.
   A monotonic stack finds both in O(n).
3. Ties: extend through equal values on one side only (strict on the left, non-strict on
   the right), so each subarray is credited to exactly one index.

Follow-ups
----------
- Return only the sum of subarray minimums modulo 10^9 + 7 (the classic version).
- Largest rectangle in a histogram uses the same previous/next smaller boundaries
  (see Chapter 12 ex07).
- Count subarrays whose minimum equals a given value.

Common wrong answers
--------------------
- Using strict comparisons on both sides: duplicate minimums are counted twice.
- Using non-strict on both sides: such subarrays are not counted at all.
- Forgetting to flush the stack at the end, so indices still on it contribute nothing
  (a sentinel smaller than everything fixes this).
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> int:
    """Every start, extend right with running min and max. O(n^2)."""
    raise NotImplementedError("TODO")


def sum_of_minimums(nums: list[int]) -> int:
    """Sum of min over all subarrays via previous-smaller / next-smaller-or-equal."""
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> int:
    """Sum of maxima minus sum of minima; maxima = -(minima of the negated list)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    for nums in ([1, 2, 3], [1, 3, 3], [4, -2, -3, 4, 1], [5], [], [2, 2, 2], [3, 1, 2, 4]):
        print(f"{nums} -> spread sum {solve(nums)} (brute {brute_force(nums)})")
    print(f"sum of minimums [3, 1, 2, 4] = {sum_of_minimums([3, 1, 2, 4])}")
    big = [(i * 7919) % 1000 for i in range(100_000)]
    print(f"100000 values -> {solve(big)}")
    print(f"minimal: {minimal([4, -2, -3, 4, 1])}")


if __name__ == "__main__":
    main()
