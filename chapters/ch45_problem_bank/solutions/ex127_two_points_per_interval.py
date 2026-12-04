"""
Exercise 127 — Smallest Set Hitting Every Interval Twice      [Tier: ◆ Extended]
Chapter 45 · Greedy and intervals · Advanced · Pattern: Sort by end, pick rightmost points · Target time: 30 min

Problem
-------
You are given closed integer intervals [s, e] with s < e. Find the size of the smallest
set S of integers such that every interval contains at least two members of S.
(Resembles the well-known "Set Intersection Size At Least Two" problem.)

Examples
--------
>>> solve([[1, 3], [1, 4], [2, 5], [3, 5]])
3
>>> solve([[1, 2], [2, 3], [2, 4], [4, 5]])
5
>>> solve([[0, 9]])
2

Constraints
-----------
- 0 <= len(intervals) <= 3000
- 0 <= s < e <= 10^8

Hidden edge cases
-----------------
- Intervals that share an end but have different starts ([1, 5] and [4, 5]): handle the
  shorter one first, or you pick points that do not help it.
- An interval that already holds exactly one chosen point needs one more, not two.
- Length-1 intervals [s, s + 1] force both endpoints.
- Empty list: 0.

Hints
-----
1. The "one point per interval" version (Chapter 20 ex10, min arrows) sorts by end and
   shoots at the end. Generalise that.
2. Points placed as far right as possible are the most useful for later intervals.
3. You only need to remember the two largest chosen points.

Approach ladder
---------------
1. Brute force — try sets of size k = 0, 1, 2, ... drawn from the integer points in
   range; return the first k that hits every interval twice. Exponential; fine for tiny
   ranges, and our referee.
2. Optimal — sort by (end ascending, start descending). Keep the two largest chosen
   points a < b. For [s, e]: if s > b, add e - 1 and e; elif s > a, add e; else it is
   already satisfied. O(n log n) time, O(1) extra space. The start-descending tie break
   makes sure that when two intervals end together, the tighter one is served first.

Complexity
----------
Optimal: O(n log n) time, O(1) extra space beyond the sort.

Follow-ups
----------
- "At least k points" per interval: keep the chosen points in a list and add the
  rightmost missing free points (O(n k)).
- Return the set itself (append the points you add).
- See also Chapter 20 ex10 (minimum arrows), the k = 1 version.

Common wrong answers
--------------------
- Breaking end ties by start ascending: [[1, 2], [2, 4], [3, 4], [4, 6]] then "adds"
  point 4 twice and answers 4 instead of 5.
- When the interval holds one point, adding e - 1 (may equal b) instead of e.
- Tracking only the last point, which cannot tell "one inside" from "two inside".
"""
from __future__ import annotations

from itertools import combinations


def brute_force(intervals: list[list[int]]) -> int:
    """Smallest k such that some k points from the range hit every interval twice."""
    if not intervals:
        return 0
    lo = min(s for s, _ in intervals)
    hi = max(e for _, e in intervals)
    points = range(lo, hi + 1)
    for k in range(2, len(points) + 1):
        for chosen in combinations(points, k):
            if all(sum(s <= p <= e for p in chosen) >= 2 for s, e in intervals):
                return k
    raise AssertionError("unreachable: all points always work")


def solve(intervals: list[list[int]]) -> int:
    """Greedy on (end asc, start desc), placing new points as far right as possible."""
    a = b = float("-inf")    # two largest chosen points, a < b
    size = 0
    for s, e in sorted(intervals, key=lambda iv: (iv[1], -iv[0])):
        if s > b:            # holds no chosen point
            a, b = e - 1, e
            size += 2
        elif s > a:          # holds only b
            a, b = b, e
            size += 1
    return size


# Minimal interview version
def minimal(intervals):
    pts = []
    for s, e in sorted(intervals, key=lambda x: (x[1], -x[0])):
        have = sum(p >= s for p in pts[-2:])
        if have == 0:
            pts += [e - 1, e]
        elif have == 1:
            pts.append(e)
    return len(pts)


def main() -> None:
    for intervals in ([[1, 3], [1, 4], [2, 5], [3, 5]], [[1, 2], [2, 3], [2, 4], [4, 5]],
                      [[0, 9]], [], [[1, 5], [4, 5]], [[0, 1], [2, 3], [4, 5]]):
        print(f"{intervals} -> {solve(intervals)}")
    sample = [[1, 4], [2, 6], [5, 7], [0, 2], [3, 8]]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
