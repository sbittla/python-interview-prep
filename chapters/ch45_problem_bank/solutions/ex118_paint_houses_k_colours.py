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

Approach ladder
---------------
1. Brute force — try all k^n colourings and keep the valid cheapest. O(n * k^n) time.
2. Memoised — recursion on (house, previous colour). O(n * k) states, O(k) each:
   O(n k^2) time, O(n k) space, O(n) depth.
3. Tabulated — dp[i][c] from dp[i-1][*] with an O(k) inner min. O(n k^2) time, O(n k) space.
4. Optimal — keep only the previous row's minimum, its colour, and the second minimum.
   O(n k) time, O(1) extra space. We move up because the inner min over "all colours but
   one" is the same two numbers for every c.

Complexity
----------
Optimal: O(n k) time, O(1) extra space.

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
    n = len(costs)
    if n == 0:
        return 0
    k = len(costs[0])
    best = None
    for colours in product(range(k), repeat=n):
        if any(colours[i] == colours[i + 1] for i in range(n - 1)):
            continue
        total = sum(costs[i][c] for i, c in enumerate(colours))
        best = total if best is None else min(best, total)
    return -1 if best is None else best


def memoised(costs: list[list[int]]) -> int:
    n = len(costs)
    if n == 0:
        return 0
    k = len(costs[0])
    INF = float("inf")

    @lru_cache(maxsize=None)
    def go(i: int, prev: int) -> float:
        if i == n:
            return 0
        return min((costs[i][c] + go(i + 1, c) for c in range(k) if c != prev), default=INF)

    ans = go(0, -1)
    return -1 if ans == INF else int(ans)


def tabulated(costs: list[list[int]]) -> int:
    n = len(costs)
    if n == 0:
        return 0
    k = len(costs[0])
    INF = float("inf")
    dp = [row[:] for row in costs]
    for i in range(1, n):
        for c in range(k):
            prev = min((dp[i - 1][d] for d in range(k) if d != c), default=INF)
            dp[i][c] = costs[i][c] + prev
    ans = min(dp[-1])
    return -1 if ans == INF else int(ans)


def solve(costs: list[list[int]]) -> int:
    """Carry (min1, colour of min1, min2) from row to row."""
    n = len(costs)
    if n == 0:
        return 0
    k = len(costs[0])
    if k == 1:
        return costs[0][0] if n == 1 else -1
    min1, min1_colour, min2 = 0, -1, 0  # "row -1": everything costs 0, no colour forbidden
    for row in costs:
        new1, new1_colour, new2 = float("inf"), -1, float("inf")
        for c, price in enumerate(row):
            total = price + (min2 if c == min1_colour else min1)
            if total < new1:
                new1, new1_colour, new2 = total, c, new1
            elif total < new2:
                new2 = total
        min1, min1_colour, min2 = new1, new1_colour, new2
    return int(min1)


# Minimal interview version
def minimal(costs):
    if not costs:
        return 0
    prev = costs[0][:]
    for row in costs[1:]:
        order = sorted(range(len(row)), key=prev.__getitem__)
        a = order[0]
        b = prev[order[1]] if len(order) > 1 else float("inf")
        prev = [x + (b if c == a else prev[a]) for c, x in enumerate(row)]
    ans = min(prev)
    return -1 if ans == float("inf") else ans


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
