"""
Exercise 123 — Split Interviewees Between Two Cities           [Tier: ★ Core]
Chapter 45 · Greedy and intervals · Intermediate · Pattern: Sort by cost difference (regret) · Target time: 15 min

Problem
-------
2n candidates must be flown in for interviews: exactly n to city A and n to city B.
costs[i] = [a_i, b_i] is the fare for candidate i to each city. Return the minimum total
fare. (Resembles the well-known "Two City Scheduling" problem.)

Examples
--------
>>> solve([[10, 20], [30, 200], [400, 50], [30, 20]])
110
>>> solve([[5, 5], [7, 7]])
12
>>> solve([])
0

Constraints
-----------
- len(costs) is even, 0 <= len(costs) <= 10^5
- 1 <= a_i, b_i <= 10^4

Hidden edge cases
-----------------
- Everyone is cheaper in A: you still must send exactly half to B.
- Equal differences (ties) do not change the optimal total.
- Empty input: 0.

Hints
-----
1. Start by sending everyone to A. Moving candidate i to B changes the total by b_i - a_i.
2. You must move exactly n people. Which n moves are cheapest?

Approach ladder
---------------
1. Brute force — try every way to choose the n people for A (combinations).
   O(C(2n, n) * n) time; only works for 2n <= ~16.
2. DP — dp[i][j] = best cost for the first i people with j sent to A. O(n^2) time and
   space. Correct, but slower than needed.
3. Optimal — sort by a_i - b_i; the first n (who gain most by going to A) go to A,
   the rest to B. O(n log n) time. We move up because the exchange argument shows any
   swap out of sorted order cannot lower the total.

Complexity
----------
Optimal: O(n log n) time, O(n) space for the sort (O(n) with quickselect on the difference).

Follow-ups
----------
- k cities with fixed quotas: this becomes min-cost flow / assignment.
- Unequal quotas (p to A, q to B): same sort, split at p.

Common wrong answers
--------------------
- Greedily sending each person to their cheaper city and ignoring the n/n quota.
- Sorting by a_i alone, or by min(a_i, b_i).
- Sorting by the absolute difference, which loses which city is cheaper.
"""
from __future__ import annotations

from itertools import combinations


def brute_force(costs: list[list[int]]) -> int:
    """Try every set of n people for city A."""
    m = len(costs)
    best = None
    for group_a in combinations(range(m), m // 2):
        chosen = set(group_a)
        total = sum(costs[i][0] if i in chosen else costs[i][1] for i in range(m))
        best = total if best is None or total < best else best
    return best if best is not None else 0


def dp(costs: list[list[int]]) -> int:
    """dp[j] = best cost so far with j people sent to A."""
    m = len(costs)
    n = m // 2
    inf = float("inf")
    best = [0] + [inf] * n
    for i, (a, b) in enumerate(costs):
        new = [inf] * (n + 1)
        for j in range(min(i, n) + 1):
            if best[j] == inf:
                continue
            sent_b = i - j
            if j + 1 <= n:
                new[j + 1] = min(new[j + 1], best[j] + a)
            if sent_b + 1 <= n:
                new[j] = min(new[j], best[j] + b)
        best = new
    return int(best[n])


def solve(costs: list[list[int]]) -> int:
    """Sort by a - b: the most negative values gain most from going to A."""
    order = sorted(costs, key=lambda c: c[0] - c[1])
    n = len(costs) // 2
    return sum(a for a, _ in order[:n]) + sum(b for _, b in order[n:])


# Minimal interview version
def minimal(costs):
    costs = sorted(costs, key=lambda c: c[0] - c[1])
    n = len(costs) // 2
    return sum(c[0] for c in costs[:n]) + sum(c[1] for c in costs[n:])


def main() -> None:
    for costs in ([[10, 20], [30, 200], [400, 50], [30, 20]], [[5, 5], [7, 7]], [],
                  [[1, 100], [2, 100], [3, 100], [4, 100]]):
        print(f"costs={costs} -> {solve(costs)}")
    sample = [[259, 770], [448, 54], [926, 667], [184, 139], [840, 118], [577, 469]]
    print(f"sample -> {solve(sample)}")
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"dp agrees: {dp(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
