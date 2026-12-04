"""
Exercise 023 — Count Zero-Sum Quadruples Across Four Lists  [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Intermediate · Pattern: Meet in the middle with pair sums · Target time: 15 min

Problem
-------
Given four integer lists a, b, c, d (not necessarily the same length), count the index
quadruples (i, j, k, l) with a[i] + b[j] + c[k] + d[l] == target (default 0). Indices
are counted, so equal values at different positions are different quadruples.
(Resembles the well-known "4Sum II" problem; adds a target and unequal lengths.)

Examples
--------
>>> solve([1, 2], [-2, -1], [-1, 2], [0, 2])
2
>>> solve([0], [0], [0], [0])
1
>>> solve([1, 1], [1], [1], [1], target=4)
2

Constraints
-----------
- 0 <= len of each list <= 200
- -2^28 <= values <= 2^28

Hidden edge cases
-----------------
- Any list empty: the answer is 0.
- Duplicates multiply: [0, 0] x4 gives 16 quadruples, not 1.
- A nonzero target: the complement is target - (c + d), not -(c + d).

Hints
-----
1. Split the four lists into two halves: (a, b) and (c, d).
2. Store every a + b sum with its multiplicity; for each c + d look up the complement.

Approach ladder
---------------
1. Brute force — four nested loops. O(n^4) time: 1.6 * 10^9 for n = 200.
2. Three loops + Counter of d — O(n^3) time, O(n) space. Still 8 * 10^6 * constant.
3. Optimal — Counter of all a + b sums, then for every c + d add count[target - c - d].
   O(n^2) time, O(n^2) space. We move up because splitting the sum in half turns
   one O(n^4) search into two O(n^2) enumerations.

Complexity
----------
Optimal: O(n^2) time, O(n^2) extra space.

Follow-ups
----------
- k lists: split into two groups of k/2, O(n^(k/2)) time.
- Return the distinct VALUE quadruples instead of a count (sort + two pointers; see the
  4Sum family and Chapter 10 ex01, 3Sum).
- Memory-limited: sort both pair-sum lists and walk them with two pointers.

Common wrong answers
--------------------
- Using a set of a + b sums instead of a Counter, losing multiplicities.
- Breaking after the first complement match.
- Pairing the lists inconsistently (a + b for the table, then b + d for the lookups):
  the halves must partition the four lists, or quadruples are miscounted.
"""
from __future__ import annotations

import random
from collections import Counter
from itertools import product


def brute_force(a: list[int], b: list[int], c: list[int], d: list[int], target: int = 0) -> int:
    return sum(1 for w, x, y, z in product(a, b, c, d) if w + x + y + z == target)


def three_loops(a: list[int], b: list[int], c: list[int], d: list[int], target: int = 0) -> int:
    dc = Counter(d)
    return sum(dc[target - w - x - y] for w in a for x in b for y in c)


def solve(a: list[int], b: list[int], c: list[int], d: list[int], target: int = 0) -> int:
    """Meet in the middle: count a+b sums, look up each c+d complement."""
    ab = Counter(x + y for x in a for y in b)
    return sum(ab.get(target - z - w, 0) for z in c for w in d)


# Minimal interview version
def minimal(a, b, c, d, target=0):
    ab = Counter(x + y for x in a for y in b)
    return sum(ab[target - z - w] for z in c for w in d)


def main() -> None:
    cases = [([1, 2], [-2, -1], [-1, 2], [0, 2], 0), ([0], [0], [0], [0], 0),
             ([1, 1], [1], [1], [1], 4), ([0, 0], [0, 0], [0, 0], [0, 0], 0), ([], [1], [1], [1], 0)]
    for a, b, c, d, t in cases:
        print(f"{a} {b} {c} {d} target={t} -> {solve(a, b, c, d, t)}")
    print(f"brute force agrees: {all(brute_force(*cs) == solve(*cs) for cs in cases)}")
    print(f"minimal agrees: {all(minimal(*cs) == solve(*cs) for cs in cases)}")
    rng = random.Random(23)
    big = [[rng.randint(-50, 50) for _ in range(200)] for _ in range(4)]
    print(f"four lists of 200 values in [-50, 50]: {solve(*big)} zero-sum quadruples")


if __name__ == "__main__":
    main()
