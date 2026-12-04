"""
Exercise 126 — Most Courses Finished Before Their Deadlines   [Tier: ◆ Extended]
Chapter 45 · Greedy and intervals · Advanced · Pattern: Deadline order + max-heap swap-out · Target time: 30 min

Problem
-------
courses[i] = [duration, last_day]: course i takes `duration` consecutive days and must
be finished on or before day `last_day`. You start on day 1, take one course at a time,
and may skip courses. Return the maximum number of courses you can finish. (Resembles
the well-known "Course Schedule III" problem.)

Examples
--------
>>> solve([[100, 200], [200, 1300], [1000, 1250], [2000, 3200]])
3
>>> solve([[1, 2]])
1
>>> solve([[3, 2], [4, 3]])
0

Constraints
-----------
- 0 <= len(courses) <= 10^4
- 1 <= duration, last_day <= 10^4

Hidden edge cases
-----------------
- A course longer than its own deadline can never be taken.
- Swapping helps: after [5, 5] a later [1, 5] and [1, 6] fit only if the 5 is dropped.
- Equal deadlines: order among them does not matter for feasibility.
- Empty list: 0.

Hints
-----
1. If a set of courses is feasible at all, it is feasible in deadline order.
2. Walk courses by deadline and keep the chosen ones. When the total time overflows the
   current deadline, which chosen course should you give up?
3. Dropping the longest course frees the most time and loses only one course.

Approach ladder
---------------
1. Brute force — every subset, check it in deadline order. O(2^n * n) time.
2. DP — sort by deadline, dp[t] = max courses finishing by total time t (0/1 knapsack
   on time). O(n * D) time, O(D) space where D is the largest deadline.
3. Optimal — sort by deadline; push each duration onto a max-heap and add it to the
   running time; if time exceeds the deadline, pop the longest course. O(n log n) time,
   O(n) space. We move up because the answer no longer depends on D.

Complexity
----------
Optimal: O(n log n) time, O(n) space.

Follow-ups
----------
- Maximise total weight instead of count: back to DP (weighted job scheduling).
- Return the schedule itself (the heap holds the chosen durations; keep indices too).
- See also Chapter 20 ex01 (activity selection) for a fixed-time cousin.

Common wrong answers
--------------------
- Sorting by duration (shortest first) and ignoring deadlines.
- Skipping a course that does not fit instead of swapping out the longest one taken.
- Using a min-heap, so the shortest course is dropped.
"""
from __future__ import annotations

import heapq
from itertools import combinations


def _feasible(chosen) -> bool:
    day = 0
    for d, last in sorted(chosen, key=lambda c: c[1]):
        day += d
        if day > last:
            return False
    return True


def brute_force(courses: list[list[int]]) -> int:
    """Largest subset that works in deadline order."""
    for k in range(len(courses), 0, -1):
        if any(_feasible(group) for group in combinations(courses, k)):
            return k
    return 0


def dp(courses: list[list[int]]) -> int:
    """0/1 knapsack on total time, courses in deadline order."""
    if not courses:
        return 0
    limit = max(last for _, last in courses)
    best = [-1] * (limit + 1)        # best[t] = most courses with total time exactly t
    best[0] = 0
    for d, last in sorted(courses, key=lambda c: c[1]):
        for t in range(last, d - 1, -1):
            if best[t - d] >= 0:
                best[t] = max(best[t], best[t - d] + 1)
    return max(best)


def solve(courses: list[list[int]]) -> int:
    """Deadline order; when time overflows, drop the longest course so far."""
    heap: list[int] = []         # max-heap of chosen durations (negated)
    time = 0
    for d, last in sorted(courses, key=lambda c: c[1]):
        heapq.heappush(heap, -d)
        time += d
        if time > last:
            time += heapq.heappop(heap)   # removes the longest (adds a negative)
    return len(heap)


# Minimal interview version
def minimal(courses):
    h, t = [], 0
    for d, last in sorted(courses, key=lambda c: c[1]):
        t += d
        heapq.heappush(h, -d)
        if t > last:
            t += heapq.heappop(h)
    return len(h)


def main() -> None:
    for courses in ([[100, 200], [200, 1300], [1000, 1250], [2000, 3200]], [[1, 2]],
                    [[3, 2], [4, 3]], [], [[5, 5], [1, 5], [1, 6]], [[2, 3], [2, 3], [2, 4]]):
        print(f"{courses} -> max courses {solve(courses)}")
    sample = [[3, 7], [2, 4], [4, 9], [1, 2], [5, 12], [2, 6]]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"dp agrees: {dp(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
