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

Approach ladder
---------------
1. Brute force — try T = 1, 2, 3, ... with the capped-sum test until it fails.
   O(answer * m) time; hopeless when the answer is ~10^9.
2. Optimal — binary search the largest feasible T in [0, sum // n]. O(m log(sum / n))
   time, O(1) space. The sufficiency of the test is the exchange argument to explain:
   capped batteries can be scheduled round-robin without one battery ever serving two
   machines in the same minute.
3. Greedy alternative — sort descending; while the largest battery exceeds the average
   of what is left (sum / n), dedicate it to one machine and drop both. The remaining
   average is the answer. O(m log m).

Complexity
----------
Optimal: O(m log(sum / n)) time, O(1) extra space.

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
    return sum(min(b, t) for b in batteries) >= n * t


def brute_force(n: int, batteries: list[int]) -> int:
    t = 0
    while feasible(n, batteries, t + 1):
        t += 1
    return t


def solve(n: int, batteries: list[int]) -> int:
    """Largest T with sum(min(b, T)) >= n * T (last-True binary search)."""
    lo, hi = 0, sum(batteries) // n
    while lo < hi:
        mid = (lo + hi + 1) // 2          # round up so lo = mid always progresses
        if feasible(n, batteries, mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def greedy(n: int, batteries: list[int]) -> int:
    """Dedicate oversized batteries to their own machine; average the rest."""
    b = sorted(batteries, reverse=True)
    total = sum(b)
    i = 0
    while b[i] > total // n:
        total -= b[i]
        n -= 1
        i += 1
    return total // n


# Minimal interview version
def minimal(n, batteries):
    lo, hi = 0, sum(batteries) // n
    while lo < hi:
        t = (lo + hi + 1) // 2
        if sum(min(b, t) for b in batteries) >= n * t:
            lo = t
        else:
            hi = t - 1
    return lo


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
