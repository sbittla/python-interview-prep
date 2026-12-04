"""
Exercise 121 — First Customer You Cannot Give Change To        [Tier: ★ Core]
Chapter 45 · Greedy and intervals · Beginner · Pattern: Greedy (spend the largest note first) · Target time: 10 min

Problem
-------
A stall sells one drink for 5 coins. Customers queue up and each pays with a single 5,
10 or 20 note, in the order given by `bills`. You start with no cash and must hand back
exact change using only the notes customers have already paid with. Return the index of
the first customer you cannot give change to, or -1 if everyone is served. (A twist on
the well-known "Lemonade Change" problem, which only asks yes/no.)

Examples
--------
>>> solve([5, 5, 5, 10, 20])
-1
>>> solve([5, 5, 10, 10, 20])
4
>>> solve([10])
0

Constraints
-----------
- 0 <= len(bills) <= 10^5
- Every bill is 5, 10 or 20.

Hidden edge cases
-----------------
- Empty queue: -1.
- The very first customer pays with 10 or 20: index 0.
- A 20 when you hold one 10 and one 5: must use the 10 (10 + 5), not wait for three 5s.
- 20 notes are never useful as change, so do not count them.

Hints
-----
1. You only ever need to know how many 5s and 10s you hold.
2. For a 20 there are two ways to pay 15 back. Which one keeps you more flexible later?

Approach ladder
---------------
1. Brute force — at every 20, try both ways of paying (10+5 and 5+5+5) and search all
   branches for the longest servable prefix. Exponential in the number of 20s (memoised
   on (i, fives, tens) it is O(n^3) states). It is the referee for the greedy.
2. Optimal — greedy: for a 20 prefer 10+5, fall back to 5+5+5. A 5 can pay any change
   and a 10 can only help with a 20, so spending the 10 first never hurts. O(n) time,
   O(1) space. We move up because the exchange argument makes the search pointless.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Price p and arbitrary note values: greedy can fail (non-canonical change); use a DP.
- Customers may wait at the end of the queue once: simulate with a deque.

Common wrong answers
--------------------
- Paying a 20 with 5+5+5 before trying 10+5 (fails on [5, 5, 5, 5, 10, 20, 10, 10]).
- Counting the 20s as change and using them for nothing, or letting counts go negative.
- Returning True/False instead of the index the question asked for.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(bills: list[int]) -> int:
    """Try every way of paying change; the longest servable prefix tells us the index."""
    n = len(bills)

    @lru_cache(maxsize=None)
    def served(i: int, fives: int, tens: int) -> int:
        if i == n:
            return n
        b = bills[i]
        if b == 5:
            return served(i + 1, fives + 1, tens)
        if b == 10:
            return served(i + 1, fives - 1, tens + 1) if fives >= 1 else i
        best = i
        if tens >= 1 and fives >= 1:
            best = max(best, served(i + 1, fives - 1, tens - 1))
        if fives >= 3:
            best = max(best, served(i + 1, fives - 3, tens))
        return best

    reach = served(0, 0, 0)
    return -1 if reach == n else reach


def solve(bills: list[int]) -> int:
    """Greedy: for a 20 spend a 10 first, because 5s are the more flexible note."""
    fives = tens = 0
    for i, b in enumerate(bills):
        if b == 5:
            fives += 1
        elif b == 10:
            if fives == 0:
                return i
            fives -= 1
            tens += 1
        else:  # 20 needs 15 back
            if tens and fives:
                tens -= 1
                fives -= 1
            elif fives >= 3:
                fives -= 3
            else:
                return i
    return -1


# Minimal interview version
def minimal(bills):
    f = t = 0
    for i, b in enumerate(bills):
        if b == 5:
            f += 1
        elif b == 10:
            f, t = f - 1, t + 1
        elif t and f:
            f, t = f - 1, t - 1
        else:
            f -= 3
        if f < 0:
            return i
    return -1


def main() -> None:
    for bills in ([5, 5, 5, 10, 20], [5, 5, 10, 10, 20], [10], [], [5, 10, 5, 20, 5, 20],
                  [5, 5, 5, 5, 20, 20, 20]):
        print(f"bills={bills} -> first unservable index {solve(bills)}")
    sample = [5, 5, 10, 5, 20, 5, 10, 20, 20]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
