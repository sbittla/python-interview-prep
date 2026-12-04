"""
Exercise 130 — Bitwise AND of Every Number in a Range        [Tier: ◆ Extended]
Chapter 45 · Bit manipulation and math · Intermediate · Pattern: Common binary prefix · Target time: 15 min

Problem
-------
Given 0 <= lo <= hi, return lo & (lo + 1) & ... & hi. (Resembles the well-known
"Bitwise AND of Numbers Range" problem.)

Examples
--------
>>> solve(5, 7)
4
>>> solve(0, 0)
0
>>> solve(1, 2147483647)
0

Constraints
-----------
- 0 <= lo <= hi <= 2^31 - 1 (the method works for any size in Python)

Hidden edge cases
-----------------
- lo == hi: the answer is lo itself.
- lo == 0: always 0.
- Range crossing a power of two (7..8): 0, because the top bit flips.
- Huge ranges: looping over every number times out.

Hints
-----
1. If some bit flips anywhere between lo and hi, it is 0 in the answer.
2. Once a bit position changes inside the range, every lower bit has taken both values.
3. So the answer is the common left prefix of lo and hi, padded with zeros.

Approach ladder
---------------
1. Brute force — AND every number from lo to hi. O(hi - lo) time; stop early once the
   running value is 0. Too slow for ranges of size 2^31.
2. Optimal — shift both right until equal, counting shifts, then shift back.
   O(log hi) time, O(1) space. We move up because the answer only depends on the
   shared prefix.
3. Alternative — while hi > lo: hi &= hi - 1 (clear the lowest set bit). Same bound,
   often fewer steps.

Complexity
----------
Optimal: O(log hi) time, O(1) space.

Follow-ups
----------
- Bitwise OR of a range (common prefix, then all ones below it).
- XOR of 0..n has a period-4 closed form; XOR of lo..hi = f(hi) ^ f(lo - 1).

Common wrong answers
--------------------
- Looping over the range (TLE for wide ranges).
- Returning lo & hi, which ignores the numbers in between (5 & 7 is 5, the answer is 4).
- Shifting only one of the two numbers.
"""
from __future__ import annotations


def brute_force(lo: int, hi: int) -> int:
    acc = lo
    for x in range(lo + 1, hi + 1):
        acc &= x
        if acc == 0:
            break
    return acc


def clear_low_bits(lo: int, hi: int) -> int:
    """Drop hi's lowest set bit until hi is no longer above lo."""
    while hi > lo:
        hi &= hi - 1
    return hi


def solve(lo: int, hi: int) -> int:
    """Common binary prefix of lo and hi, zero-padded."""
    shift = 0
    while lo != hi:
        lo >>= 1
        hi >>= 1
        shift += 1
    return lo << shift


# Minimal interview version
def minimal(lo, hi):
    while hi > lo:
        hi &= hi - 1
    return hi


def main() -> None:
    for lo, hi in ((5, 7), (0, 0), (1, 2**31 - 1), (12, 15), (7, 8), (26, 30), (1000, 1000)):
        print(f"AND[{lo}..{hi}] = {solve(lo, hi)}")
    print(f"brute force agrees: {all(brute_force(a, b) == solve(a, b) for a in range(60) for b in range(a, 70))}")
    print(f"clear-low-bits agrees: {clear_low_bits(26, 30) == solve(26, 30)}")
    print(f"minimal version: {minimal(12, 15)}")


if __name__ == "__main__":
    main()
