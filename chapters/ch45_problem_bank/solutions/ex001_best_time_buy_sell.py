"""
Exercise 001 — Best Single Buy-and-Sell Profit              [Tier: ★ Core]
Chapter 45 · Arrays and strings · Beginner · Pattern: Running minimum · Target time: 10 min

Problem
-------
`prices[i]` is the price of one share on day i. You may buy one share on some day and
sell it on a strictly later day, at most once. Return the largest profit you can make,
or 0 if every possible trade loses money. Also return the (buy_day, sell_day) pair for
one best trade from `best_days`, or None when no trade makes a profit.
(Resembles the well-known "Best Time to Buy and Sell Stock" problem.)

Examples
--------
>>> solve([7, 1, 5, 3, 6, 4])
5
>>> solve([7, 6, 4, 3, 1])
0
>>> best_days([7, 1, 5, 3, 6, 4])
(1, 4)

Constraints
-----------
- 0 <= len(prices) <= 10^5
- 0 <= prices[i] <= 10^4

Hidden edge cases
-----------------
- Empty list or a single day: no trade is possible, profit 0.
- Strictly falling prices: answer 0, never a negative number.
- The global minimum comes AFTER the global maximum ([5, 9, 1, 2]): "max minus min" is wrong.
- Flat prices: profit 0 and best_days returns None.

Hints
-----
1. If you sell on day j, which buy day is best? Only the cheapest day before j matters.
2. Carry the cheapest price seen so far as you scan left to right.

Approach ladder
---------------
1. Brute force — try every pair i < j. O(n^2) time, O(1) space. Too slow for 10^5 days.
2. Optimal — one pass keeping the minimum price so far; at each day the best sale is
   price - min_so_far. O(n) time, O(1) space. We move up because each day only needs
   one remembered number, not every earlier day.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Unlimited transactions (sum every positive day-to-day rise).
- At most k transactions, or a cooldown day after selling (dynamic programming;
  see Chapter 19 ex09).
- A transaction fee per trade.

Common wrong answers
--------------------
- Returning max(prices) - min(prices), ignoring that the buy must come first.
- Updating the minimum before computing today's profit is fine; computing profit
  against a minimum taken from a LATER day is not.
- Initialising best profit to -inf and returning a negative number for falling prices.
"""
from __future__ import annotations


def brute_force(prices: list[int]) -> int:
    """Try every (buy, sell) pair."""
    best = 0
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            best = max(best, prices[j] - prices[i])
    return best


def solve(prices: list[int]) -> int:
    """One pass with the running minimum."""
    best = 0
    low = float("inf")
    for p in prices:
        if p < low:
            low = p
        elif p - low > best:
            best = p - low
    return best


def best_days(prices: list[int]) -> tuple[int, int] | None:
    """Days (buy, sell) of one most profitable trade, earliest such pair; None if no profit."""
    best, pair = 0, None
    low_day = 0
    for day, p in enumerate(prices):
        if p < prices[low_day]:
            low_day = day
        elif p - prices[low_day] > best:
            best, pair = p - prices[low_day], (low_day, day)
    return pair


# Minimal interview version
def minimal(prices):
    best, low = 0, float("inf")
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best


def main() -> None:
    cases = [[7, 1, 5, 3, 6, 4], [7, 6, 4, 3, 1], [5, 9, 1, 2], [3, 3, 3], [], [4]]
    for prices in cases:
        print(f"prices={prices} -> profit {solve(prices)}, days {best_days(prices)}")
    print(f"brute force agrees: {all(brute_force(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
