"""
Exercise 002 — Rotate an Array Right by k                   [Tier: ★ Core]
Chapter 45 · Arrays and strings · Beginner · Pattern: Triple reversal · Target time: 10 min

Problem
-------
Shift every element of `nums` k places to the right, in place; elements that fall off
the end wrap around to the front. `k` may be larger than the length of the list, and
may be 0. The function returns None; the caller sees the rotated list.
(Resembles the well-known "Rotate Array" problem.)

Examples
--------
>>> a = [1, 2, 3, 4, 5, 6, 7]; solve(a, 3); a
[5, 6, 7, 1, 2, 3, 4]
>>> a = [-1, -100, 3, 99]; solve(a, 2); a
[3, 99, -1, -100]

Constraints
-----------
- 0 <= len(nums) <= 10^5
- 0 <= k <= 10^9
- O(1) extra space for the optimal answer.

Hidden edge cases
-----------------
- Empty list: `k % 0` raises ZeroDivisionError — guard it.
- k a multiple of len(nums): the list is unchanged.
- k much larger than n (10^9): rotating one step at a time would never finish.
- Single element.

Hints
-----
1. Reduce k first: rotating by n is the same as not rotating.
2. Reversing the whole list puts the last k elements at the front, but backwards.
   What fixes the order inside each part?

Approach ladder
---------------
1. Brute force — rotate by one step, k times. O(n*k) time, O(1) space. Too slow.
2. Extra array — write nums[i] to position (i + k) % n of a copy. O(n) time, O(n) space.
3. Optimal — reverse all, then reverse the first k and the last n-k. O(n) time,
   O(1) space. We move up because the reversal trick needs no copy at all.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Rotate left instead (use n - k).
- Cyclic-replacement version: follow each element's chain of moves (gcd(n, k) cycles).
- Rotate a string to check whether one string is a rotation of another (s2 in s1 + s1).

Common wrong answers
--------------------
- `nums = nums[-k:] + nums[:-k]` rebinds the local name; the caller's list is unchanged.
- Forgetting `k %= n`, so `nums[-k:]` with k > n silently returns the whole list.
- With k == 0, `nums[-0:]` is the whole list and `nums[:-0]` is empty — the slice
  version doubles or drops elements unless k is reduced and guarded.
"""
from __future__ import annotations


def brute_force(nums: list[int], k: int) -> None:
    """Rotate one step at a time (k reduced first so tests stay fast)."""
    if not nums:
        return
    for _ in range(k % len(nums)):
        nums.insert(0, nums.pop())


def extra_array(nums: list[int], k: int) -> None:
    n = len(nums)
    out = [0] * n
    for i, x in enumerate(nums):
        out[(i + k) % n] = x
    nums[:] = out


def _reverse(nums: list[int], lo: int, hi: int) -> None:
    while lo < hi:
        nums[lo], nums[hi] = nums[hi], nums[lo]
        lo += 1
        hi -= 1


def solve(nums: list[int], k: int) -> None:
    """Triple reversal, in place."""
    n = len(nums)
    if n == 0:
        return
    k %= n
    _reverse(nums, 0, n - 1)
    _reverse(nums, 0, k - 1)
    _reverse(nums, k, n - 1)


# Minimal interview version
def minimal(nums, k):
    if nums:
        k %= len(nums)
        nums[:] = nums[-k:] + nums[:-k] if k else nums


def main() -> None:
    cases = [([1, 2, 3, 4, 5, 6, 7], 3), ([-1, -100, 3, 99], 2), ([1, 2, 3], 3),
             ([1, 2, 3], 0), ([9], 5), ([], 4), ([1, 2, 3, 4], 10**9 + 1)]
    for nums, k in cases:
        a = list(nums)
        solve(a, k)
        print(f"rotate {nums} by {k} -> {a}")
    agree = True
    for nums, k in cases:
        a, b, c = list(nums), list(nums), list(nums)
        solve(a, k)
        extra_array(b, k)
        minimal(c, k)
        agree &= a == b == c
    print(f"extra-array and minimal versions agree: {agree}")


if __name__ == "__main__":
    main()
