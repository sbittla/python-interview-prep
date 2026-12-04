"""
Exercise 005 — Balance Point of an Array                    [Tier: ★ Core]
Chapter 45 · Arrays and strings · Beginner · Pattern: Prefix sums · Target time: 10 min

Problem
-------
Return the leftmost index i such that the sum of the elements strictly to the left of i
equals the sum of the elements strictly to the right of i. The element at i belongs to
neither side; an empty side sums to 0. Return -1 if no such index exists.
(Resembles the well-known "Find Pivot Index" problem.)

Examples
--------
>>> solve([1, 7, 3, 6, 5, 6])
3
>>> solve([1, 2, 3])
-1
>>> solve([2, 1, -1])
0

Constraints
-----------
- 0 <= len(nums) <= 10^4
- -1000 <= nums[i] <= 1000 (negative values allowed)

Hidden edge cases
-----------------
- Index 0 can be the answer (right side sums to 0 with negatives).
- The last index can be the answer.
- Several balance points: return the leftmost.
- Single element: always index 0. Empty list: -1.
- Negative numbers mean you cannot stop early when the left sum "passes" half.

Hints
-----
1. right_sum = total - left_sum - nums[i].
2. Compute the total once, then sweep left to right updating left_sum.

Approach ladder
---------------
1. Brute force — for every i, sum both sides with slices. O(n^2) time.
2. Optimal — one pass with a running left sum and the total. O(n) time, O(1) space.
   We move up because each step only adds one element to the left side.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Return every balance point, not just the first.
- Split the array into two non-empty parts with equal sums (the pivot belongs to the left).
- 2-D: find a row whose rows above and below have equal sums.
- See Chapter 10 (prefix sums) for range-sum queries built on the same idea.

Common wrong answers
--------------------
- Including nums[i] in one of the sides.
- Building a full prefix array when a running sum suffices (works, but O(n) space).
- Comparing 2 * left == total (forgets to subtract nums[i]).
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> int:
    for i in range(len(nums)):
        if sum(nums[:i]) == sum(nums[i + 1:]):
            return i
    return -1


def solve(nums: list[int]) -> int:
    """Running left sum against the fixed total."""
    total = sum(nums)
    left = 0
    for i, x in enumerate(nums):
        if left == total - left - x:
            return i
        left += x
    return -1


# Minimal interview version
def minimal(nums):
    total, left = sum(nums), 0
    for i, x in enumerate(nums):
        if 2 * left + x == total:
            return i
        left += x
    return -1


def main() -> None:
    cases = [[1, 7, 3, 6, 5, 6], [1, 2, 3], [2, 1, -1], [5], [], [0, 0, 0], [-1, -1, 0, 1, 1, 0],
             [1, -1, 4]]
    for nums in cases:
        print(f"{nums} -> {solve(nums)}")
    print(f"brute force agrees: {all(brute_force(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
