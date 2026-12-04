"""
Exercise 039 — Count Subarrays With Exactly k Distinct Values  [Tier: ◆ Extended]
Chapter 45 · Sliding window · Advanced · Pattern: exactly(k) = atMost(k) - atMost(k-1) · Target time: 30 min

Problem
-------
Given a list of integers and an integer k >= 1, count the contiguous non-empty slices
that contain exactly k distinct values. (Resembles the well-known "Subarrays with K
Different Integers" problem.)

Examples
--------
>>> solve([1, 2, 1, 2, 3], 2)
7
>>> solve([1, 2, 1, 3, 4], 3)
3
>>> solve([5, 5, 5], 1)
6

Constraints
-----------
- 0 <= len(nums) <= 2 * 10^4
- 1 <= k <= len(nums) + 1 (k may exceed the number of distinct values)

Hidden edge cases
-----------------
- k larger than the number of distinct values: 0.
- All values equal and k == 1: n * (n + 1) / 2.
- Empty list: 0.
- The answer can be about n^2 / 2 — fine for Python ints.

Hints
-----
1. "Exactly k" is not monotone, so a single window cannot count it directly. "At most k"
   is monotone.
2. For a window [left, right] with at most k kinds, every slice ending at right and
   starting in [left, right] also has at most k kinds: that is right - left + 1 slices.

Approach ladder
---------------
1. Brute force — for each start, extend with a set and count the ends where the set
   has size exactly k (stop once it exceeds k). O(n^2) time.
2. Optimal — at_most(k) - at_most(k - 1), each a shrinking window that adds
   right - left + 1 per step. O(n) time, O(k) space; two passes.
3. One pass, three pointers — keep two left edges (the leftmost and the rightmost start
   giving exactly k kinds) and add their gap + 1 per right end. Same O(n), one pass, but
   harder to get right under pressure.

Complexity
----------
Optimal: O(n) time, O(k) extra space.

Follow-ups
----------
- Exactly k ODD numbers (same trick with an odd counter, or prefix counts).
- Slices with sum exactly S over 0/1 values (atMost(S) - atMost(S - 1)).

Common wrong answers
--------------------
- Running one window and adding 1 whenever len(counts) == k: misses the many shorter
  slices that also end at `right`.
- Computing at_most(k) - at_most(k) or forgetting that at_most(0) is 0.
- Not deleting keys whose count drops to zero.
"""
from __future__ import annotations

from collections import Counter


def brute_force(nums: list[int], k: int) -> int:
    total = 0
    for i in range(len(nums)):
        kinds: set[int] = set()
        for j in range(i, len(nums)):
            kinds.add(nums[j])
            if len(kinds) > k:
                break
            total += len(kinds) == k
    return total


def at_most(nums: list[int], k: int) -> int:
    """Number of slices with at most k distinct values."""
    counts: dict[int, int] = {}
    left = total = 0
    for right, x in enumerate(nums):
        counts[x] = counts.get(x, 0) + 1
        while len(counts) > k:
            y = nums[left]
            counts[y] -= 1
            if counts[y] == 0:
                del counts[y]
            left += 1
        total += right - left + 1
    return total


def solve(nums: list[int], k: int) -> int:
    return at_most(nums, k) - at_most(nums, k - 1)


def one_pass(nums: list[int], k: int) -> int:
    """Two left edges: `far` (window has <= k kinds) and `near` (window has <= k-1 kinds)."""
    far_counts: Counter[int] = Counter()
    near_counts: Counter[int] = Counter()
    far = near = total = 0
    for x in nums:
        far_counts[x] += 1
        near_counts[x] += 1
        while len(far_counts) > k:
            far_counts[nums[far]] -= 1
            if not far_counts[nums[far]]:
                del far_counts[nums[far]]
            far += 1
        while len(near_counts) > k - 1:
            near_counts[nums[near]] -= 1
            if not near_counts[nums[near]]:
                del near_counts[nums[near]]
            near += 1
        total += near - far            # starts in [far, near) give exactly k kinds
    return total


# Minimal interview version
def minimal(nums, k):
    def most(k):
        c, left, total = Counter(), 0, 0
        for right, x in enumerate(nums):
            c[x] += 1
            while len(c) > k:
                c[nums[left]] -= 1
                if not c[nums[left]]:
                    del c[nums[left]]
                left += 1
            total += right - left + 1
        return total
    return most(k) - most(k - 1)


def main() -> None:
    for nums, k in (([1, 2, 1, 2, 3], 2), ([1, 2, 1, 3, 4], 3), ([5, 5, 5], 1),
                    ([1, 2], 3), ([], 1), ([1, 2, 3], 3)):
        print(f"exactly {k} distinct in {nums}: {solve(nums, k)}")
    sample = [2, 1, 2, 3, 1, 1, 4, 2, 2, 3]
    print(f"brute force agrees: {all(brute_force(sample, k) == solve(sample, k) for k in range(1, 6))}")
    print(f"one-pass agrees: {all(one_pass(sample, k) == solve(sample, k) for k in range(1, 6))}")
    print(f"minimal version: {minimal(sample, 2)}")


if __name__ == "__main__":
    main()
