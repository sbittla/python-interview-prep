"""
Exercise 125 — Shuttle Capacity Check                          [Tier: ★ Core]
Chapter 45 · Greedy and intervals · Intermediate · Pattern: Event sweep / difference array · Target time: 15 min

Problem
-------
A shuttle drives one way along a road with mile markers 0, 1, 2, ... and never turns
back. trips[i] = [riders, board, alight] means `riders` people get on at marker `board`
and off at marker `alight` (board < alight). At any marker, people alighting leave
before anyone boards. Return the first marker at which the shuttle would hold more than
`capacity` riders, or -1 if every trip fits. (A twist on the well-known "Car Pooling"
problem, which only asks yes/no.)

Examples
--------
>>> solve([[2, 1, 5], [3, 3, 7]], 4)
3
>>> solve([[2, 1, 5], [3, 3, 7]], 5)
-1
>>> solve([[3, 2, 7], [3, 7, 9], [8, 3, 9]], 11)
-1

Constraints
-----------
- 0 <= len(trips) <= 10^5, 1 <= riders <= 100
- 0 <= board < alight <= 10^9, 1 <= capacity <= 10^5

Hidden edge cases
-----------------
- One trip alights at the marker where the next boards: those riders never overlap.
- A single trip already over capacity: its board marker.
- Huge markers (10^9) rule out a dense array; sort events instead.
- Empty trip list: -1.

Hints
-----
1. Only the markers where someone boards or alights change the load.
2. Turn each trip into two events: (+riders at board) and (-riders at alight).
3. At equal markers process the alighting (-) events first.

Approach ladder
---------------
1. Brute force — for every board marker, add up the riders of all trips active there
   (board <= x < alight). O(n^2) time, O(1) space.
2. Difference array — add at board, subtract at alight over a dense array of markers,
   then prefix-sum. O(n + M) time and space where M is the largest marker; great when
   M is small, useless at 10^9.
3. Optimal — sort the 2n events by (marker, delta) so negatives come first, then sweep
   a running load. O(n log n) time, O(n) space, independent of M. We move up because
   it handles sparse, huge coordinates.

Complexity
----------
Optimal: O(n log n) time, O(n) space.

Follow-ups
----------
- Peak load and where it happens (track max during the sweep).
- Rides arrive online: keep a sorted map of deltas, or a segment tree with range add.
- See also Chapter 17 ex09 (meeting rooms), the same sweep counting overlaps.

Common wrong answers
--------------------
- Treating alight as inclusive (riders still aboard at `alight`).
- Processing boardings before alightings at the same marker.
- Checking the load only at the end of the sweep.
"""
from __future__ import annotations


def brute_force(trips: list[list[int]], capacity: int) -> int:
    """For each boarding marker (in order) sum the riders aboard there."""
    for x in sorted({b for _, b, _ in trips}):
        load = sum(r for r, b, a in trips if b <= x < a)
        if load > capacity:
            return x
    return -1


def difference_array(trips: list[list[int]], capacity: int) -> int:
    """Dense array of deltas, prefix-summed. Needs small markers."""
    if not trips:
        return -1
    size = max(a for _, _, a in trips) + 1
    delta = [0] * size
    for r, b, a in trips:
        delta[b] += r
        delta[a] -= r
    load = 0
    for x, d in enumerate(delta):
        load += d
        if load > capacity:
            return x
    return -1


def solve(trips: list[list[int]], capacity: int) -> int:
    """Sort (marker, delta) events; alighting (-) sorts before boarding (+)."""
    events = []
    for r, b, a in trips:
        events.append((b, r))
        events.append((a, -r))
    events.sort()
    load = 0
    for marker, d in events:
        load += d
        if load > capacity:
            return marker
    return -1


# Minimal interview version
def minimal(trips, capacity):
    load = 0
    for x, d in sorted([(b, r) for r, b, _ in trips] + [(a, -r) for r, _, a in trips]):
        load += d
        if load > capacity:
            return x
    return -1


def main() -> None:
    cases = [
        ([[2, 1, 5], [3, 3, 7]], 4),
        ([[2, 1, 5], [3, 3, 7]], 5),
        ([[3, 2, 7], [3, 7, 9], [8, 3, 9]], 11),
        ([[5, 0, 3], [5, 3, 6]], 5),       # alight before board at marker 3
        ([[9, 4, 8]], 8),
        ([], 1),
        ([[1, 0, 10**9], [2, 5 * 10**8, 10**9]], 2),
    ]
    for trips, cap in cases:
        print(f"capacity={cap} trips={trips} -> first overflow marker {solve(trips, cap)}")
    trips, cap = cases[2]
    print(f"brute force agrees: {brute_force(trips, cap) == solve(trips, cap)}")
    print(f"difference array agrees: {difference_array(trips, cap) == solve(trips, cap)}")
    print(f"minimal version: {minimal(*cases[0])}")


if __name__ == "__main__":
    main()
