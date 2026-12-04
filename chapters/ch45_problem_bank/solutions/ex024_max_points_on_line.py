"""
Exercise 024 — Most Points on One Straight Line             [Tier: ◆ Extended]
Chapter 45 · Hash maps and sets · Advanced · Pattern: Normalised slope as a hash key · Target time: 35 min

Problem
-------
Given a list of points with integer coordinates, return the largest number of points
that lie on a single straight line. Points MAY repeat; every copy counts.
(Resembles the well-known "Max Points on a Line" problem; the original version assumes
distinct points — duplicates are the twist here.)

Examples
--------
>>> solve([(1, 1), (2, 2), (3, 3)])
3
>>> solve([(1, 1), (3, 2), (5, 3), (4, 1), (2, 3), (1, 4)])
4
>>> solve([(0, 0), (0, 0), (1, 1)])
3

Constraints
-----------
- 0 <= len(points) <= 300
- -10^4 <= x, y <= 10^4

Hidden edge cases
-----------------
- 0, 1 or 2 points: the answer is len(points).
- Vertical lines: dx == 0 (division by zero if you compute dy / dx).
- Floating-point slopes: 1/3 and 0.333... from different pairs may hash differently;
  huge coordinates make distinct slopes collide after rounding.
- Sign ambiguity: (dy, dx) = (1, -2) and (-1, 2) are the same slope — normalise the sign.
- Duplicates of the anchor point lie on EVERY line through it; all points identical
  means the answer is len(points).

Hints
-----
1. Fix an anchor point. Any line through it is identified by its direction alone.
2. Represent a direction exactly: divide (dy, dx) by their gcd and force dx > 0
   (or dx == 0 and dy > 0).

Approach ladder
---------------
1. Brute force — for every pair (i, j) defining a line, count all points collinear with
   them using the cross product (dx1 * dy2 == dx2 * dy1). O(n^3) time, O(1) space.
   All-duplicate input needs a special case.
2. Optimal — for each anchor, a dict of normalised directions to the other points,
   plus a duplicate counter; best = max over anchors of duplicates + max direction
   count. O(n^2) time (gcd is O(log C)), O(n) space per anchor. We move up because
   one hash pass per anchor replaces the inner scan.

Complexity
----------
Optimal: O(n^2 log C) time where C bounds the coordinates, O(n) extra space.

Follow-ups
----------
- Points arrive one by one; report the best line after each insertion.
- Floating-point coordinates: snap to a tolerance or use fractions.Fraction keys.
- Count the number of distinct lines with at least k points.

Common wrong answers
--------------------
- Float slopes (dy / dx): precision collisions and ZeroDivisionError for vertical lines.
- Forgetting sign normalisation, so (1, -1) and (-1, 1) become different keys.
- Adding the anchor's duplicates only when the direction dict is non-empty, which
  under-counts when every point is a duplicate.
- Resetting the duplicate counter outside the anchor loop.
"""
from __future__ import annotations

from collections import Counter
from math import gcd


def brute_force(points: list[tuple[int, int]]) -> int:
    n = len(points)
    if n <= 2:
        return n
    best = 0
    for i in range(n):
        for j in range(i + 1, n):
            (x1, y1), (x2, y2) = points[i], points[j]
            dx, dy = x2 - x1, y2 - y1
            if dx == 0 and dy == 0:
                # i and j coincide: count only the points equal to them
                count = sum(1 for p in points if p == points[i])
            else:
                count = sum(1 for (x, y) in points if dx * (y - y1) == dy * (x - x1))
            best = max(best, count)
    return best


def _direction(dx: int, dy: int) -> tuple[int, int]:
    g = gcd(dx, dy)
    dx, dy = dx // g, dy // g
    if dx < 0 or (dx == 0 and dy < 0):
        dx, dy = -dx, -dy
    return dx, dy


def solve(points: list[tuple[int, int]]) -> int:
    """For each anchor: count exact normalised directions, plus duplicates of the anchor."""
    n = len(points)
    if n <= 2:
        return n
    best = 0
    for i, (x1, y1) in enumerate(points):
        dirs: dict[tuple[int, int], int] = {}
        same = 1  # the anchor itself
        top = 0
        for x2, y2 in points[i + 1:]:
            if x2 == x1 and y2 == y1:
                same += 1
                continue
            key = _direction(x2 - x1, y2 - y1)
            dirs[key] = dirs.get(key, 0) + 1
            top = max(top, dirs[key])
        best = max(best, same + top)
    return best


# Minimal interview version
def minimal(points):
    best = min(len(points), 2)
    for i, (x1, y1) in enumerate(points):
        c, dup = Counter(), 1
        for x2, y2 in points[i + 1:]:
            dx, dy = x2 - x1, y2 - y1
            if dx == dy == 0:
                dup += 1
                continue
            g = gcd(dx, dy) * (1 if dx > 0 or (dx == 0 and dy > 0) else -1)
            c[dx // g, dy // g] += 1
        best = max(best, dup + max(c.values(), default=0))
    return best


def main() -> None:
    cases = [
        [(1, 1), (2, 2), (3, 3)],
        [(1, 1), (3, 2), (5, 3), (4, 1), (2, 3), (1, 4)],
        [(0, 0), (0, 0), (1, 1)],
        [(5, 5)] * 4,
        [(0, 0), (0, 1), (0, -7), (3, 3)],
        [(0, 0), (10_000, 9_999), (-10_000, -9_999), (10_000, 10_000)],
        [], [(1, 2)],
    ]
    for pts in cases:
        print(f"{pts} -> {solve(pts)}")
    print(f"brute force agrees: {all(brute_force(p) == solve(p) for p in cases)}")
    print(f"minimal agrees: {all(minimal(p) == solve(p) for p in cases)}")
    a, b = 1 / 3, 0.1 / 0.3
    print(f"float slope trap: 1/3 == 0.1/0.3 -> {a == b}")


if __name__ == "__main__":
    main()
