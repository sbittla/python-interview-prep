"""
Exercise 019 — Longest Off-by-One Subsequence               [Tier: ◆ Extended]
Chapter 45 · Hash maps and sets · Beginner · Pattern: Frequency map + neighbour lookup · Target time: 10 min

Problem
-------
A list is "harmonious" if its maximum and minimum differ by EXACTLY 1. Return the length
of the longest harmonious subsequence of `nums` (any subset of positions, order kept —
order does not matter for the answer). Return 0 if there is none.
(Resembles the well-known "Longest Harmonious Subsequence" problem.)

Examples
--------
>>> solve([1, 3, 2, 2, 5, 2, 3, 7])
5
>>> solve([1, 2, 3, 4])
2
>>> solve([1, 1, 1, 1])
0

Constraints
-----------
- 0 <= len(nums) <= 2 * 10^4
- -10^9 <= nums[i] <= 10^9

Hidden edge cases
-----------------
- All equal values: max - min == 0, so the answer is 0, not len(nums).
- Empty list -> 0.
- Negative values and huge values: an array indexed by value is impossible.
- Values v and v + 1 both rare but v alone very common: v alone does not count.

Hints
-----
1. A subsequence is just a choice of elements — so only the COUNTS of values matter.
2. A harmonious choice uses exactly two values, v and v + 1.

Approach ladder
---------------
1. Brute force — for each value v, count elements equal to v or v + 1 (requiring at
   least one of each). O(n^2) time, O(1) space.
2. Sort — sort, then for each run of v find the run of v + 1. O(n log n) time.
3. Optimal — Counter, then for each key v with v + 1 present, best = max(count[v] +
   count[v + 1]). O(n) time, O(k) space. We move up because a dict answers "how many
   v + 1?" in O(1).

Complexity
----------
Optimal: O(n) time, O(k) extra space for k distinct values.

Follow-ups
----------
- Max - min <= d instead of == 1: sort and use a sliding window.
- Return the subsequence (indices) itself.
- Stream of values: maintain the best length after each insertion.

Common wrong answers
--------------------
- Counting v + 1 even when it is absent (Counter returns 0, giving count[v] alone).
- Counting with a defaultdict(int) and reading d[v + 1] while iterating over d: the read
  inserts a key, raising "dictionary changed size during iteration" (Counter does not insert).
- Treating "subsequence" as "subarray" and using a window over the unsorted list.
"""
from __future__ import annotations

from collections import Counter


def brute_force(nums: list[int]) -> int:
    best = 0
    for v in set(nums):
        low = sum(1 for x in nums if x == v)
        high = sum(1 for x in nums if x == v + 1)
        if low and high:
            best = max(best, low + high)
    return best


def solve(nums: list[int]) -> int:
    """Count values, pair each value with value + 1."""
    counts = Counter(nums)
    best = 0
    for v, c in counts.items():
        if v + 1 in counts:
            best = max(best, c + counts[v + 1])
    return best


# Minimal interview version
def minimal(nums):
    c = Counter(nums)
    return max((c[v] + c[v + 1] for v in c if v + 1 in c), default=0)


def main() -> None:
    cases = [[1, 3, 2, 2, 5, 2, 3, 7], [1, 2, 3, 4], [1, 1, 1, 1], [], [-1, 0, -1, 5],
             [10**9, 10**9 - 1, 10**9]]
    for nums in cases:
        print(f"{nums} -> {solve(nums)}")
    print(f"brute force agrees: {all(brute_force(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
