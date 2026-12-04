"""
Exercise 122 — Count Intervals Not Covered by Another          [Tier: ★ Core]
Chapter 45 · Greedy and intervals · Intermediate · Pattern: Sort by (start asc, end desc) + running max end · Target time: 15 min

Problem
-------
You are given closed intervals [a, b] with a < b. Interval [a, b] is covered by [c, d]
when c <= a and b <= d. Remove every interval that is covered by some OTHER interval
in the list (of two identical intervals, keep exactly one) and return how many remain.
(Resembles the well-known "Remove Covered Intervals" problem.)

Examples
--------
>>> solve([[1, 4], [3, 6], [2, 8]])
2
>>> solve([[1, 4], [2, 3]])
1
>>> solve([[1, 2], [1, 2]])
1

Constraints
-----------
- 0 <= len(intervals) <= 10^5
- 0 <= a < b <= 10^9

Hidden edge cases
-----------------
- Same start, different ends: [1, 3] is covered by [1, 5]. Sorting by start alone puts
  the shorter one first and misses this.
- Duplicate intervals cover each other; one copy must survive.
- Touching intervals such as [1, 3] and [3, 5] do not cover each other.
- Empty list: 0.

Hints
-----
1. After sorting by start, an interval can only be covered by one that came earlier.
2. Among earlier intervals, only the largest end seen so far matters.
3. Break start ties so that the longer interval comes first.

Approach ladder
---------------
1. Brute force — for each interval, scan all others for a cover (treat an identical
   copy as a cover only if it appears earlier). O(n^2) time, O(1) space.
2. Optimal — sort by (start, -end), sweep keeping max_end; an interval with
   end <= max_end is covered, otherwise it survives and raises max_end. O(n log n) time,
   O(n) for the sort. We move up because one sort plus one pass beats all pairs.

Complexity
----------
Optimal: O(n log n) time, O(n) space for the sorted copy.

Follow-ups
----------
- Return the surviving intervals themselves (append in the sweep).
- Count, for each interval, how many intervals cover it (sort + Fenwick tree on ends).
- See also Chapter 17 ex05 (merge intervals), which uses the same sort-then-sweep shape.

Common wrong answers
--------------------
- Sorting by start only, so [1, 3] is checked before [1, 5] and survives.
- Using end < max_end (strict), which keeps duplicates twice.
- Comparing only with the previous interval instead of the running maximum end.
"""
from __future__ import annotations


def brute_force(intervals: list[list[int]]) -> int:
    """Check every pair; an identical copy only counts as a cover if it comes first."""
    keep = 0
    for i, (a, b) in enumerate(intervals):
        covered = False
        for j, (c, d) in enumerate(intervals):
            if i == j:
                continue
            if c <= a and b <= d and ((c, d) != (a, b) or j < i):
                covered = True
                break
        keep += not covered
    return keep


def solve(intervals: list[list[int]]) -> int:
    """Sort by start ascending, end descending; survivors push the running max end."""
    remaining = 0
    max_end = float("-inf")
    for _, end in sorted(intervals, key=lambda iv: (iv[0], -iv[1])):
        if end > max_end:
            remaining += 1
            max_end = end
    return remaining


# Minimal interview version
def minimal(intervals):
    count, reach = 0, -1
    for _, e in sorted(intervals, key=lambda x: (x[0], -x[1])):
        if e > reach:
            count, reach = count + 1, e
    return count


def main() -> None:
    for intervals in ([[1, 4], [3, 6], [2, 8]], [[1, 4], [2, 3]], [[1, 2], [1, 2]],
                      [[1, 3], [1, 5], [3, 5]], [], [[0, 10], [1, 9], [2, 8], [3, 12]]):
        print(f"{intervals} -> {solve(intervals)} remain")
    sample = [[1, 6], [2, 4], [2, 6], [5, 9], [6, 9], [0, 3]]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
