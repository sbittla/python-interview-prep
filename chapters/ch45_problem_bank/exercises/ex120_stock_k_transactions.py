"""
Exercise 120 — Best Profit With at Most k Trades               [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Advanced · Pattern: State-machine DP (trades used x holding) · Target time: 35 min

Problem
-------
prices[d] is a stock's price on day d. You may complete at most k trades, where a trade
is one buy followed later by one sell, and you may hold at most one share at a time.
Return the maximum total profit (0 if no trade helps). (Resembles the well-known "Best
Time to Buy and Sell Stock IV" problem.) See also: exercise 001 (k = 1) and Chapter 19
ex09 (unlimited trades with cooldown).

Examples
--------
>>> solve(2, [2, 4, 1])
2
>>> solve(2, [3, 2, 6, 5, 0, 3])
7
>>> solve(0, [1, 5])
0

Constraints
-----------
- 0 <= k <= 10^9; 0 <= len(prices) <= 1000; 0 <= prices[d] <= 1000.

Hidden edge cases
-----------------
- k = 0 or fewer than 2 days: 0.
- Huge k (k >= n // 2): the limit never binds — sum every positive day-to-day rise,
  O(n) instead of allocating k-sized arrays.
- Falling prices: 0, never negative.
- Selling and re-buying on the same day is allowed but never helps.

Hints
-----
1. State on each day: how many trades have been started, and whether you hold a share.
2. buy[j] = best cash after starting the j-th trade; sell[j] = best cash after finishing it.
3. Update j from k down to 1 within a day (or upwards, it is safe here: a same-day
   sell-then-buy cannot add profit).

Follow-ups
----------
- Add a transaction fee per trade (subtract it on sell).
- Return the trades themselves (store decisions, or use the valley/peak + merge approach).
- O(n log n) for any k: take valley-peak pairs and merge or drop the cheapest with a heap.

Common wrong answers
--------------------
- Allocating k-sized tables for k = 10^9 (memory error) instead of the n/2 shortcut.
- Counting a trade on buy and again on sell (halving the effective k).
- Initialising buy[] with 0 instead of -infinity, which allows selling a share never bought.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(k: int, prices: list[int]) -> int:
    """Act-or-wait recursion, no caching (small n)."""
    raise NotImplementedError("TODO")


def memoised(k: int, prices: list[int]) -> int:
    raise NotImplementedError("TODO")


def tabulated(k: int, prices: list[int]) -> int:
    """dp[d][j][h]: best cash after day d with j trades started, holding h."""
    raise NotImplementedError("TODO")


def solve(k: int, prices: list[int]) -> int:
    """buy[j]/sell[j] arrays, with the unlimited-trades shortcut."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(k, prices):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [(2, [2, 4, 1]), (2, [3, 2, 6, 5, 0, 3]), (0, [1, 5]), (1, [7, 6, 4, 3, 1]),
             (1, [1, 2, 4, 2, 5, 7, 2, 4, 9, 0]), (2, [1, 2, 4, 2, 5, 7, 2, 4, 9, 0]),
             (10**9, [1, 3, 2, 8, 4, 9]), (3, []), (2, [5])]
    for k, prices in cases:
        print(f"k={k:<10} {prices} -> {solve(k, prices)}")
    long = [(d * 37) % 101 for d in range(1000)]
    print(f"1000 days, k=50 -> {solve(50, long)}; k=1e9 -> {solve(10**9, long)}")
    print(f"all rungs agree on cases: "
          f"{all(brute_force(min(k, 6), p) == memoised(k, p) == tabulated(k, p) == minimal(k, p) == solve(k, p) for k, p in cases)}")


if __name__ == "__main__":
    main()
