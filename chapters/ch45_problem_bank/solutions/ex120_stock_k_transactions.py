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

Approach ladder
---------------
1. Brute force — recursion over (day, trades left, holding) trying "act" or "wait", without
   caching. O(2^n) time, O(n) depth.
2. Memoised — cache (day, trades left, holding). O(n k) states: O(n k) time and space.
3. Tabulated — dp[day][j][holding] filled forwards. O(n k) time, O(n k) space.
4. Space-optimised — arrays buy[0..k], sell[0..k] updated per day. O(n k) time, O(k)
   space; plus the k >= n/2 shortcut, so time is O(n * min(k, n)). We move up because
   each day depends only on the day before.

Complexity
----------
Optimal: O(n * min(k, n)) time, O(min(k, n)) space.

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

    def go(day: int, left: int, holding: bool) -> int:
        if day == len(prices) or (left == 0 and not holding):
            return 0
        wait = go(day + 1, left, holding)
        if holding:
            act = prices[day] + go(day + 1, left - 1, False)  # sell completes a trade
        else:
            act = -prices[day] + go(day + 1, left, True)
        return max(wait, act)

    return go(0, k, False)


def memoised(k: int, prices: list[int]) -> int:
    k = min(k, len(prices) // 2)

    @lru_cache(maxsize=None)
    def go(day: int, left: int, holding: bool) -> int:
        if day == len(prices) or (left == 0 and not holding):
            return 0
        wait = go(day + 1, left, holding)
        if holding:
            act = prices[day] + go(day + 1, left - 1, False)
        else:
            act = -prices[day] + go(day + 1, left, True)
        return max(wait, act)

    return go(0, k, False)


def tabulated(k: int, prices: list[int]) -> int:
    """dp[d][j][h]: best cash after day d with j trades started, holding h."""
    n = len(prices)
    k = min(k, n // 2)
    if n == 0 or k == 0:
        return 0
    NEG = float("-inf")
    dp = [[[NEG, NEG] for _ in range(k + 1)] for _ in range(n + 1)]
    dp[0][0][0] = 0
    for d in range(n):
        p = prices[d]
        for j in range(k + 1):
            for h in (0, 1):
                cur = dp[d][j][h]
                if cur == NEG:
                    continue
                dp[d + 1][j][h] = max(dp[d + 1][j][h], cur)  # wait
                if h == 0 and j < k:
                    dp[d + 1][j + 1][1] = max(dp[d + 1][j + 1][1], cur - p)  # buy starts trade j+1
                if h == 1:
                    dp[d + 1][j][0] = max(dp[d + 1][j][0], cur + p)  # sell
    return int(max(dp[n][j][0] for j in range(k + 1)))


def solve(k: int, prices: list[int]) -> int:
    """buy[j]/sell[j] arrays, with the unlimited-trades shortcut."""
    n = len(prices)
    if n < 2 or k == 0:
        return 0
    if k >= n // 2:
        return sum(max(0, prices[i + 1] - prices[i]) for i in range(n - 1))
    NEG = float("-inf")
    buy = [NEG] * (k + 1)
    sell = [0] * (k + 1)
    for p in prices:
        for j in range(k, 0, -1):
            sell[j] = max(sell[j], buy[j] + p)
            buy[j] = max(buy[j], sell[j - 1] - p)
    return int(max(sell))


# Minimal interview version
def minimal(k, prices):
    if not prices or not k:
        return 0
    k = min(k, len(prices) // 2)
    buy = [float("-inf")] * (k + 1)
    sell = [0] * (k + 1)
    for p in prices:
        for j in range(1, k + 1):
            buy[j] = max(buy[j], sell[j - 1] - p)
            sell[j] = max(sell[j], buy[j] + p)
    return int(sell[k])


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
