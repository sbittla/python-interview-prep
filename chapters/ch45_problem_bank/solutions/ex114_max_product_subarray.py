"""
Exercise 114 — Largest Product of a Contiguous Run              [Tier: ★ Core]
Chapter 45 · Dynamic programming · Intermediate · Pattern: Track both max and min ending here · Target time: 20 min

Problem
-------
Given a non-empty list of integers, return the largest product of any non-empty
contiguous sub-list. (Resembles the well-known "Maximum Product Subarray" problem.)
See also: exercise 007 (maximum subarray sum) — sign flips are what make products harder.

Examples
--------
>>> solve([2, 3, -2, 4])
6
>>> solve([-2, 0, -1])
0
>>> solve([-2, 3, -4])
24

Constraints
-----------
- 1 <= len(nums) <= 2 * 10^4; -10 <= nums[i] <= 10.

Hidden edge cases
-----------------
- A single negative number: the answer is that negative number, not 0.
- Zeros split the list into independent pieces.
- An even number of negatives can turn the smallest product into the largest.

Hints
-----
1. The best product ending at i comes from nums[i] alone, or nums[i] times the best OR the
   worst product ending at i-1 (a negative times the most negative is large).
2. Keep both hi(i) and lo(i).

Approach ladder
---------------
1. Brute force — every (start, end) pair with a running product. O(n^2) time, O(1) space.
2. Memoised — recursive ends(i) returning (hi, lo) for runs ending at i, cached. O(n) time,
   O(n) space and O(n) recursion depth (too deep for 2 * 10^4 in CPython).
3. Tabulated — arrays hi[i], lo[i] filled left to right. O(n) time, O(n) space.
4. Space-optimised — two running variables. O(n) time, O(1) space. We move up because each
   step reads only the previous pair.

Complexity
----------
Optimal: O(n) time, O(1) space.

Follow-ups
----------
- Return the sub-list itself (track the start index of hi and lo).
- Products of floats in (0, 1): logs turn it into a sum problem — but negatives still need care.
- Largest product of exactly k contiguous elements (sliding window with zero counts).

Common wrong answers
--------------------
- Kadane's algorithm on products, tracking only the maximum.
- Initialising the answer to 0 (wrong for [-3]).
- Updating hi before computing lo from the old hi.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(nums: list[int]) -> int:
    """All start/end pairs with a running product."""
    best = nums[0]
    for i in range(len(nums)):
        prod = 1
        for j in range(i, len(nums)):
            prod *= nums[j]
            best = max(best, prod)
    return best


def memoised(nums: list[int]) -> int:
    """ends(i) = (max, min) product of a run ending at i."""

    @lru_cache(maxsize=None)
    def ends(i: int) -> tuple[int, int]:
        x = nums[i]
        if i == 0:
            return x, x
        hi, lo = ends(i - 1)
        cands = (x, x * hi, x * lo)
        return max(cands), min(cands)

    return max(ends(i)[0] for i in range(len(nums)))


def tabulated(nums: list[int]) -> int:
    n = len(nums)
    hi = [0] * n
    lo = [0] * n
    hi[0] = lo[0] = nums[0]
    for i in range(1, n):
        x = nums[i]
        cands = (x, x * hi[i - 1], x * lo[i - 1])
        hi[i], lo[i] = max(cands), min(cands)
    return max(hi)


def solve(nums: list[int]) -> int:
    """Running max and min products ending here."""
    hi = lo = best = nums[0]
    for x in nums[1:]:
        if x < 0:
            hi, lo = lo, hi  # a negative swaps the roles
        hi = max(x, hi * x)
        lo = min(x, lo * x)
        best = max(best, hi)
    return best


# Minimal interview version
def minimal(nums):
    hi = lo = best = nums[0]
    for x in nums[1:]:
        hi, lo = max(x, hi * x, lo * x), min(x, hi * x, lo * x)
        best = max(best, hi)
    return best


def main() -> None:
    cases = [[2, 3, -2, 4], [-2, 0, -1], [-2, 3, -4], [-3], [0], [-1, -1], [2, -5, -2, -4, 3], [-2, -3, 0, -2, -40]]
    for nums in cases:
        print(f"{nums} -> {solve(nums)}")
    long = [(-1) ** i * (i % 3 + 1) if i % 50 else 0 for i in range(20_000)]
    print(f"20000 elements with zeros every 50: {len(str(solve(long)))}-digit product")
    print(f"all rungs agree: "
          f"{all(brute_force(c) == memoised(c) == tabulated(c) == minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
