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
    raise NotImplementedError("TODO")


def _direction(dx: int, dy: int) -> tuple[int, int]:
    raise NotImplementedError("TODO")


def solve(points: list[tuple[int, int]]) -> int:
    """For each anchor: count exact normalised directions, plus duplicates of the anchor."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(points):
    raise NotImplementedError("TODO")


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
