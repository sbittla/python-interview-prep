"""
Exercise 118 — Paint a Street With k Colours, Neighbours Differ [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Advanced · Pattern: Row DP with best / second-best trick · Target time: 30 min

Problem
-------
A street has n houses in a row and k paint colours. costs[i][c] is the price of painting
house i with colour c. Paint every house so that no two adjacent houses share a colour,
and return the minimum total price. If it is impossible (k = 1 with two or more houses),
return -1. (Resembles the well-known "Paint House II" problem.) See also: Chapter 19
ex02 (house robber) — another "neighbour constraint" row DP.

Examples
--------
>>> solve([[1, 5, 3], [2, 9, 4]])
5
>>> solve([[8]])
8
>>> solve([[1], [2]])
-1

Constraints
-----------
- 0 <= n <= 1000; 1 <= k <= 100 (every row has k entries); 0 <= costs[i][c] <= 10^4.

Hidden edge cases
-----------------
- n = 0: cost 0.
- k = 1: possible only when n <= 1.
- Ties: two colours share the row minimum — the "second best" then equals the best.
- k = 2 forces alternation; the DP still handles it.

Hints
-----
1. best(i, c) = costs[i][c] + min over c' != c of best(i-1, c').
2. That inner minimum is the row minimum, unless c is the colour achieving it — then use
   the second smallest. Keep both from the previous row.

Follow-ups
----------
- Return the colouring (store each row's argmin choices).
- Houses in a circle: run the DP k times, each time fixing the first house's colour and
  forbidding that colour on the last house (O(n k^2) total).
- No three consecutive houses with the same colour (state = colour and run length).

Common wrong answers
--------------------
- Taking the global minimum of the previous row without excluding the same colour.
- Mishandling ties: when two colours tie for the minimum, either may be used next to the other.
- Returning 0 or crashing for k = 1, n >= 2 instead of -1.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import product


def brute_force(costs: list[list[int]]) -> int:
    """All k^n colourings (tiny inputs only)."""
    raise NotImplementedError("TODO")


def memoised(costs: list[list[int]]) -> int:
    raise NotImplementedError("TODO")


def tabulated(costs: list[list[int]]) -> int:
    raise NotImplementedError("TODO")


def solve(costs: list[list[int]]) -> int:
    """Carry (min1, colour of min1, min2) from row to row."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(costs):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        [[1, 5, 3], [2, 9, 4]],
        [[8]],
        [[1], [2]],
        [],
        [[1, 1], [1, 1], [1, 1]],
        [[17, 2, 17], [16, 16, 5], [14, 3, 19]],
        [[5, 5, 9], [1, 9, 9], [5, 5, 9]],
    ]
    for costs in cases:
        print(f"{costs} -> {solve(costs)}")
    street = [[(i * 31 + c * 17) % 101 for c in range(100)] for i in range(1000)]
    print(f"1000 houses x 100 colours -> {solve(street)}")
    print(f"all rungs agree on cases: "
          f"{all(brute_force(c) == memoised(c) == tabulated(c) == minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
