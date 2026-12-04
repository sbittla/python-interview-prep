"""
Exercise 104 — Split Into k Groups With Equal Sums            [Tier: ★ Core]
Chapter 45 · Recursion and backtracking · Advanced · Pattern: Bucket backtracking with pruning → subset bitmask DP · Target time: 35 min

Problem
-------
Given a list of positive integers and an integer k, decide whether the list can be split
into k non-empty groups whose sums are all equal. Every number must be used exactly
once. (Resembles the well-known "Partition to K Equal Sum Subsets" problem.)
See also: Chapter 18 ex06/ex07 (combination sums) — here k targets are filled at once.

Examples
--------
>>> solve([4, 3, 2, 3, 5, 2, 1], 4)
True
>>> solve([1, 2, 3, 4], 3)
False
>>> solve([2, 2, 2, 2, 3, 4, 5], 4)
False

Constraints
-----------
- 1 <= k <= len(nums) <= 16; 1 <= nums[i] <= 10^4.

Hidden edge cases
-----------------
- Total not divisible by k: False immediately.
- Any single number larger than total / k: False immediately.
- k = 1 is always True; k = len(nums) needs all numbers equal.
- Many equal numbers make naive bucket search explore identical branches k! times.

Hints
-----
1. The target per group is total / k. Fill one group at a time, or place each number
   into some group.
2. Sort descending so big numbers fail fast; never try two empty buckets for the same number.
3. With n <= 16, a bitmask of used numbers fully describes progress: the current partial
   group sum is (sum of used) mod target.

Approach ladder
---------------
1. Brute force — assign each number to one of k buckets in every possible way, check the
   sums at the end. O(k^n) time, O(n) space.
2. Backtracking with pruning — numbers sorted descending, place each into a bucket that
   still has room, skip buckets with a sum already tried for this number (which also
   covers "only one empty bucket"). Still exponential in the worst case but usually fast;
   O(n + k) space.
3. Optimal (guaranteed bound) — DP over subsets: reachable[mask] is True when the numbers
   in mask can fill complete groups plus one partial group whose sum is
   sum(mask) mod target, never exceeding target. O(n * 2^n) time, O(2^n) space. We move
   up because the bound no longer depends on luck in the data.

Complexity
----------
Optimal: O(n * 2^n) time, O(2^n) space.

Follow-ups
----------
- Return the actual groups (store a parent pointer per mask).
- Matchsticks to a square is the k = 4 special case.
- Minimise the largest group sum instead (binary search + this check, or a different DP).

Common wrong answers
--------------------
- Greedy: fill one group at a time with the largest numbers that fit — on [3, 3, 2, 2, 2, 2]
  with k = 2 it builds 3+3 = 6, gets stuck short of 7, and answers False (3+2+2 twice works).
- Forgetting to undo the bucket sum when backtracking.
- Not checking divisibility first, then using integer division and a wrong target.
"""
from __future__ import annotations

from itertools import product


def _target(nums: list[int], k: int) -> int | None:
    total = sum(nums)
    if k <= 0 or total % k or (nums and max(nums) > total // k):
        return None
    return total // k


def brute_force(nums: list[int], k: int) -> bool:
    """Try every assignment of numbers to buckets (tiny inputs only)."""
    target = _target(nums, k)
    if target is None:
        return False
    for assign in product(range(k), repeat=len(nums)):
        sums = [0] * k
        for x, b in zip(nums, assign):
            sums[b] += x
        if all(s == target for s in sums):
            return True
    return False


def backtracking(nums: list[int], k: int) -> bool:
    """Place numbers (largest first) into buckets with room; skip duplicate bucket sums."""
    target = _target(nums, k)
    if target is None:
        return False
    order = sorted(nums, reverse=True)
    buckets = [0] * k

    def place(i: int) -> bool:
        if i == len(order):
            return True
        tried: set[int] = set()
        for b in range(k):
            s = buckets[b]
            if s + order[i] <= target and s not in tried:
                tried.add(s)
                buckets[b] += order[i]
                if place(i + 1):
                    return True
                buckets[b] -= order[i]
        return False

    return place(0)


def solve(nums: list[int], k: int) -> bool:
    """Subset DP: partial[mask] = sum(mask) mod target if mask is a valid filling, else -1."""
    target = _target(nums, k)
    if target is None:
        return False
    n = len(nums)
    partial = [-1] * (1 << n)
    partial[0] = 0
    for mask in range(1 << n):
        cur = partial[mask]
        if cur < 0:
            continue
        for i in range(n):
            bit = 1 << i
            if not mask & bit and cur + nums[i] <= target and partial[mask | bit] < 0:
                partial[mask | bit] = (cur + nums[i]) % target
    return partial[(1 << n) - 1] == 0


# Minimal interview version
def minimal(nums, k):
    total = sum(nums)
    if total % k:
        return False
    t = total // k
    nums = sorted(nums, reverse=True)
    if nums[0] > t:
        return False
    b = [0] * k

    def go(i):
        if i == len(nums):
            return True
        seen = set()
        for j in range(k):
            if b[j] + nums[i] <= t and b[j] not in seen:
                seen.add(b[j])
                b[j] += nums[i]
                if go(i + 1):
                    return True
                b[j] -= nums[i]
        return False

    return go(0)


def main() -> None:
    cases = [
        ([4, 3, 2, 3, 5, 2, 1], 4),
        ([1, 2, 3, 4], 3),
        ([2, 2, 2, 2, 3, 4, 5], 4),
        ([5, 5, 5, 5], 4),
        ([7], 1),
        ([1, 1, 1, 1, 2, 2, 2, 2], 4),
        ([10, 10, 10, 7, 7, 7, 7, 7, 7, 6, 6, 6], 3),
    ]
    for nums, k in cases:
        print(f"k={k} {nums} -> {solve(nums, k)}")
    big = [3] * 8 + [5] * 8
    print(f"16 numbers into 8 groups of 8 -> {solve(big, 8)}; into 3 groups -> {solve(big, 3)}")
    print(f"rungs agree on cases: {all(brute_force(n, k) == backtracking(n, k) == solve(n, k) == minimal(n, k) for n, k in cases[:6])}")


if __name__ == "__main__":
    main()
