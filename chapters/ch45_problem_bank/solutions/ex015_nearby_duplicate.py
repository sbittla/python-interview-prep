"""
Exercise 015 — Duplicate Within Distance k                  [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Beginner · Pattern: Last-seen index map / bounded set · Target time: 10 min

Problem
-------
Return True if there are two DIFFERENT indices i and j with nums[i] == nums[j] and
|i - j| <= k; otherwise return False.
(Resembles the well-known "Contains Duplicate II" problem.)

Examples
--------
>>> solve([1, 2, 3, 1], 3)
True
>>> solve([1, 2, 3, 1, 2, 3], 2)
False
>>> solve([1, 0, 1, 1], 1)
True

Constraints
-----------
- 0 <= len(nums) <= 10^5
- 0 <= k <= 10^5 (k may exceed len(nums))
- Values are arbitrary integers.

Hidden edge cases
-----------------
- k == 0: i and j must differ, so the answer is always False.
- k >= len(nums): reduces to "any duplicate at all".
- A value repeated far apart, then close: [7, 1, 2, 7, 7] with k = 1 is True. Store
  the MOST RECENT index of each value, not the first.

Hints
-----
1. For each value, which earlier occurrence is the best candidate to pair with?
2. Alternatively keep only the last k values in a set — anything older is too far.

Approach ladder
---------------
1. Brute force — for each i, compare against the next k elements. O(n * min(n, k)) time.
2. Last-seen map — dict value -> most recent index; check i - last <= k. O(n) time,
   O(n) space (one entry per distinct value).
3. Optimal for memory — sliding set of the last k values; add nums[i], evict
   nums[i - k]. O(n) time, O(min(n, k)) space. We move up when k is much smaller
   than the number of distinct values.

Complexity
----------
Optimal: O(n) time, O(min(n, k)) extra space.

Follow-ups
----------
- Values within t of each other (|nums[i] - nums[j]| <= t) and indices within k: bucket
  by value // (t + 1) for O(n) time.
- Return the closest pair distance instead of a bool.

Common wrong answers
--------------------
- Storing the FIRST index of each value and never updating it, which misses close
  repeats after a far one.
- Evicting before checking membership with an off-by-one window of size k - 1 or k + 1.
- Returning True for k == 0 when a value appears once (comparing an index with itself).
"""
from __future__ import annotations


def brute_force(nums: list[int], k: int) -> bool:
    for i in range(len(nums)):
        for j in range(i + 1, min(len(nums), i + k + 1)):
            if nums[i] == nums[j]:
                return True
    return False


def last_seen(nums: list[int], k: int) -> bool:
    last: dict[int, int] = {}
    for i, x in enumerate(nums):
        if x in last and i - last[x] <= k:
            return True
        last[x] = i
    return False


def solve(nums: list[int], k: int) -> bool:
    """Sliding set holding at most the previous k values."""
    window: set[int] = set()
    for i, x in enumerate(nums):
        if x in window:
            return True
        window.add(x)
        if len(window) > k:
            window.discard(nums[i - k])
    return False


# Minimal interview version
def minimal(nums, k):
    last = {}
    for i, x in enumerate(nums):
        if i - last.get(x, -k - 1) <= k:
            return True
        last[x] = i
    return False


def main() -> None:
    cases = [([1, 2, 3, 1], 3), ([1, 2, 3, 1, 2, 3], 2), ([1, 0, 1, 1], 1), ([1, 1], 0),
             ([], 5), ([4, 5, 6, 4], 100), ([1, 2, 1, 9, 9, 1], 1)]
    for nums, k in cases:
        print(f"{nums}, k={k} -> {solve(nums, k)}")
    print(f"brute force agrees: {all(brute_force(n, k) == solve(n, k) for n, k in cases)}")
    print(f"last-seen and minimal agree: {all(last_seen(n, k) == minimal(n, k) == solve(n, k) for n, k in cases)}")


if __name__ == "__main__":
    main()
