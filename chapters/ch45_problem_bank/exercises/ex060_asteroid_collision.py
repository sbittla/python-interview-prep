"""
Exercise 060 — Colliding Asteroids on a Line                [Tier: ★ Core]
Chapter 45 · Stacks and queues · Intermediate · Pattern: Stack simulation · Target time: 15 min

Problem
-------
Asteroids sit in a row. Each is a non-zero integer: the absolute value is its size, the
sign its direction (positive moves right, negative moves left); all move at the same speed.
When a right-mover meets a left-mover, the smaller one explodes; equal sizes both explode.
Two asteroids moving the same way never meet. Return the asteroids that survive, in order.
(Resembles the well-known "Asteroid Collision" problem.)

Examples
--------
>>> solve([5, 10, -5])
[5, 10]
>>> solve([8, -8])
[]
>>> solve([10, 2, -5])
[10]
>>> solve([-2, -1, 1, 2])
[-2, -1, 1, 2]

Constraints
-----------
- 0 <= len(asteroids) <= 10^5
- 1 <= |asteroids[i]| <= 1000; no zeros.

Hidden edge cases
-----------------
- A left-mover at the front never collides ([-3, 4] is stable).
- One big left-mover destroys a whole stack of right-movers ([1, 2, 3, -10] -> [-10]).
- Equal sizes destroy each other, and the left-mover must not continue.
- Left-movers followed by right-movers: they move apart, nothing happens.

Hints
-----
1. Only a right-mover that is already in the survivors list can hit a new left-mover.
2. Keep the survivors on a stack; a new left-mover fights the top until it dies, the top
   stops being a right-mover, or the stack is empty.

Follow-ups
----------
- Return how many asteroids exploded.
- Asteroids have different speeds: now order of collisions matters (event simulation).
- Report, for each asteroid, which one destroyed it.

Common wrong answers
--------------------
- Treating (negative, positive) neighbours as a collision — they fly apart.
- After an equal-size crash, still pushing the left-mover.
- Resolving only one collision per incoming asteroid instead of looping.
"""
from __future__ import annotations


def brute_force(asteroids: list[int]) -> list[int]:
    """Resolve the first colliding neighbour pair, then rescan."""
    raise NotImplementedError("TODO")


def solve(asteroids: list[int]) -> list[int]:
    """Stack of survivors; a left-mover fights right-movers on top."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(asteroids):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [[5, 10, -5], [8, -8], [10, 2, -5], [-2, -1, 1, 2], [1, 2, 3, -10],
             [-3, 4], [], [3, -3, 4, -1, -5]]
    for row in cases:
        print(f"{row} -> {solve(row)}")
    print(f"minimal: {minimal([1, -2, -2, -2])}")


if __name__ == "__main__":
    main()
