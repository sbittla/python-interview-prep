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

Approach ladder
---------------
1. Brute force — repeatedly scan for an adjacent (positive, negative) pair, resolve it and
   rescan. Up to n collisions, each needing an O(n) scan: O(n^2) time.
2. Optimal — one pass with a stack of survivors. Each asteroid is pushed once and popped
   at most once: O(n) time, O(n) space. We move up because a collision can only involve
   the newest survivor, so rescanning is wasted work.

Complexity
----------
Optimal: O(n) amortised time, O(n) space.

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
    row = list(asteroids)
    changed = True
    while changed:
        changed = False
        for i in range(len(row) - 1):
            a, b = row[i], row[i + 1]
            if a > 0 > b:
                if a > -b:
                    del row[i + 1]
                elif a < -b:
                    del row[i]
                else:
                    del row[i:i + 2]
                changed = True
                break
    return row


def solve(asteroids: list[int]) -> list[int]:
    """Stack of survivors; a left-mover fights right-movers on top."""
    stack: list[int] = []
    for a in asteroids:
        alive = True
        while alive and a < 0 and stack and stack[-1] > 0:
            top = stack[-1]
            if top < -a:            # top explodes, keep fighting
                stack.pop()
            elif top == -a:         # both explode
                stack.pop()
                alive = False
            else:                   # new asteroid explodes
                alive = False
        if alive:
            stack.append(a)
    return stack


# Minimal interview version
def minimal(asteroids):
    st = []
    for a in asteroids:
        while a < 0 and st and 0 < st[-1] < -a:
            st.pop()
        if a < 0 and st and st[-1] == -a:
            st.pop()
        elif a > 0 or not st or st[-1] < 0:
            st.append(a)
    return st


def main() -> None:
    cases = [[5, 10, -5], [8, -8], [10, 2, -5], [-2, -1, 1, 2], [1, 2, 3, -10],
             [-3, 4], [], [3, -3, 4, -1, -5]]
    for row in cases:
        print(f"{row} -> {solve(row)}")
    print(f"minimal: {minimal([1, -2, -2, -2])}")


if __name__ == "__main__":
    main()
