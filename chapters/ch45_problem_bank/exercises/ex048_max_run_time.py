"""
Exercise 048 — Longest Time n Machines Can Run Together      [Tier: ◆ Extended]
Chapter 45 · Binary search · Advanced · Pattern: Binary search on the answer with a capped-sum test · Target time: 30 min

Problem
-------
You have n machines and a list of batteries; batteries[i] holds that many minutes of
charge. Each machine needs one battery at a time. At any whole minute you may swap
batteries between machines freely (swaps take no time); batteries do not recharge.
Return the maximum number of whole minutes for which all n machines can run at the
same time. (Resembles the well-known "Maximum Running Time of N Computers".)

Examples
--------
>>> solve(2, [3, 3, 3])
4
>>> solve(2, [1, 1, 1, 1])
2
>>> solve(3, [10, 10, 3, 5])
8

Constraints
-----------
- 1 <= n <= len(batteries) <= 10^5
- 1 <= batteries[i] <= 10^9

Hidden edge cases
-----------------
- One huge battery cannot power two machines at once: [100, 1] with n = 2 gives 1.
- n == len(batteries): the answer is min(batteries).
- Totals up to 10^14: Python ints are fine; elsewhere use 64-bit.

Hints
-----
1. Can all n run for T minutes? A battery can contribute at most T minutes (it can only
   sit in one machine per minute), so it contributes min(b, T).
2. Running for T is possible iff sum(min(b, T)) >= n * T. That test is monotone in T.
3. The answer is at most sum(batteries) // n.

Follow-ups
----------
- Fractional minutes allowed: the greedy rung returns the exact real-valued answer.
- Each machine needs two batteries simultaneously (cap at T, need 2nT).

Common wrong answers
--------------------
- Returning sum(batteries) // n: ignores that a battery can power only one machine at
  a time ([100, 1] with n = 2).
- Using an upper bound of max(batteries) * something and overflowing in other languages.
- Midpoint rounding down in a "last True" search (`lo = mid` with mid = (lo + hi) // 2)
  loops forever; use (lo + hi + 1) // 2.
"""
from __future__ import annotations


def feasible(n: int, batteries: list[int], t: int) -> bool:
    raise NotImplementedError("TODO")


def brute_force(n: int, batteries: list[int]) -> int:
    raise NotImplementedError("TODO")


def solve(n: int, batteries: list[int]) -> int:
    """Largest T with sum(min(b, T)) >= n * T (last-True binary search)."""
    raise NotImplementedError("TODO")


def greedy(n: int, batteries: list[int]) -> int:
    """Dedicate oversized batteries to their own machine; average the rest."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n, batteries):
    raise NotImplementedError("TODO")


def main() -> None:
    for n, batteries in ((2, [3, 3, 3]), (2, [1, 1, 1, 1]), (3, [10, 10, 3, 5]), (2, [100, 1]),
                         (3, [4, 7, 2]), (1, [5, 6]), (2, [10**9, 10**9, 10**9])):
        print(f"n={n} batteries={batteries} -> minutes: {solve(n, batteries)}")
    sample = [9, 1, 4, 4, 12, 3, 30]
    print(f"brute force agrees: {all(brute_force(n, sample) == solve(n, sample) for n in range(1, 8))}")
    print(f"greedy agrees: {all(greedy(n, sample) == solve(n, sample) for n in range(1, 8))}")
    print(f"minimal version: {minimal(3, sample)}")


if __name__ == "__main__":
    main()
