"""
Exercise 021 — Fewest Bricks Crossed by a Vertical Cut      [Tier: ◆ Extended]
Chapter 45 · Hash maps and sets · Intermediate · Pattern: Count shared edge positions · Target time: 15 min

Problem
-------
A wall has several rows of bricks; `wall[i]` lists the widths of the bricks in row i
from left to right. Every row has the same total width W. Draw one vertical line from
top to bottom at an integer position strictly between 0 and W. A brick is crossed if
the line passes through its interior; passing along an edge between two bricks does not
cross either. Return the minimum number of bricks crossed.
(Resembles the well-known "Brick Wall" problem.)

Examples
--------
>>> solve([[1, 2, 2, 1], [3, 1, 2], [1, 3, 2], [2, 4], [3, 1, 2], [1, 3, 1, 1]])
2
>>> solve([[1], [1], [1]])
3

Constraints
-----------
- 1 <= number of rows <= 10^4
- 1 <= total number of bricks <= 2 * 10^4
- 1 <= brick width, and W can be as large as 2^31 - 1.

Hidden edge cases
-----------------
- Every row is a single brick: no inner edges, so every row is crossed.
- The right wall edge (position W) is not allowed — exclude each row's last brick.
- W is huge (2^31): iterating over every position 1..W-1 is impossible.

Hints
-----
1. Crossing the fewest bricks = passing through the most edges.
2. Record the position of every inner edge (prefix sums of widths) in a counter.

Approach ladder
---------------
1. Brute force — for every position x in 1..W-1, count rows where x is not an edge.
   O(W * total bricks) time. Fails for large W.
2. Optimal — count prefix-sum positions of inner edges in a dict; the answer is
   rows - (max count, or 0). O(total bricks) time, O(distinct edge positions) space.
   We move up because only edge positions can ever be optimal.

Complexity
----------
Optimal: O(B) time where B is the number of bricks, O(B) extra space.

Follow-ups
----------
- Return the best position too (ties: leftmost).
- Several cuts that must be at least d apart.
- Rows arrive as a stream: keep the counter and running best online.

Common wrong answers
--------------------
- Including the last brick's right edge (position W) and answering 0.
- `max(counter.values())` on an empty counter raises ValueError.
- Returning the max edge count instead of rows minus it.
"""
from __future__ import annotations

from collections import Counter
from itertools import accumulate


def brute_force(wall: list[list[int]]) -> int:
    width = sum(wall[0])
    edges = [set(accumulate(row[:-1])) for row in wall]
    best = len(wall)
    for x in range(1, width):
        best = min(best, sum(1 for e in edges if x not in e))
    return best


def solve(wall: list[list[int]]) -> int:
    """Count every inner edge position; cut where most edges line up."""
    edges: dict[int, int] = {}
    for row in wall:
        pos = 0
        for width in row[:-1]:
            pos += width
            edges[pos] = edges.get(pos, 0) + 1
    return len(wall) - max(edges.values(), default=0)


def best_position(wall: list[list[int]]) -> int | None:
    """Leftmost position where the minimum is achieved (None if no inner edge exists)."""
    edges = Counter(p for row in wall for p in accumulate(row[:-1]))
    if not edges:
        return None
    top = max(edges.values())
    return min(p for p, c in edges.items() if c == top)


# Minimal interview version
def minimal(wall):
    c = Counter(p for row in wall for p in accumulate(row[:-1]))
    return len(wall) - max(c.values(), default=0)


def main() -> None:
    example = [[1, 2, 2, 1], [3, 1, 2], [1, 3, 2], [2, 4], [3, 1, 2], [1, 3, 1, 1]]
    cases = [example, [[1], [1], [1]], [[2, 3], [3, 2]], [[5]], [[2**31 - 2, 1], [2**31 - 1]]]
    for wall in cases:
        print(f"{wall} -> crosses {solve(wall)}, at {best_position(wall)}")
    small = [w for w in cases if sum(w[0]) < 100]
    print(f"brute force agrees: {all(brute_force(w) == solve(w) for w in small)}")
    print(f"minimal agrees: {all(minimal(w) == solve(w) for w in cases)}")


if __name__ == "__main__":
    main()
