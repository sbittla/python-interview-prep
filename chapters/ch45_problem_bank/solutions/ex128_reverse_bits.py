"""
Exercise 128 — Reverse the Bits of a 32-bit Word               [Tier: ★ Core]
Chapter 45 · Bit manipulation and math · Beginner · Pattern: Shift-and-mask (divide-and-conquer swaps) · Target time: 10 min

Problem
-------
Treat n as an unsigned 32-bit integer. Return the unsigned integer whose bit i equals
bit 31 - i of n. (Resembles the well-known "Reverse Bits" problem.)

Examples
--------
>>> solve(0b1011)
3489660928
>>> solve(1)
2147483648
>>> solve(0)
0

Constraints
-----------
- 0 <= n < 2^32

Hidden edge cases
-----------------
- Leading zeros matter: reversing 1 gives 2^31, not 1. bin(n)[::-1] drops them.
- n = 2^32 - 1 (all ones) maps to itself.
- Python ints are unbounded: mask to 32 bits so no extra high bits leak in.

Hints
-----
1. Peel bits off the right of n and push them onto the right of the answer.
2. For the O(1) trick: swap the two 16-bit halves, then the bytes inside each half,
   then nibbles, pairs and single bits.

Approach ladder
---------------
1. String — format as 32 binary digits, reverse, parse. O(32) time with string
   allocation; correct but shows little.
2. Loop — 32 rounds of `ans = (ans << 1) | (n & 1); n >>= 1`. O(32) time, O(1) space.
   This is the interview answer.
3. Optimal — five mask-and-swap steps (16, 8, 4, 2, 1). O(log 32) = 5 operations.
   We move up when the function is called millions of times; a 256-entry byte table
   is the other classic speed-up.

Complexity
----------
Optimal: O(1) — five constant-time swaps.

Follow-ups
----------
- Called very often: cache reversed bytes in a 256-entry table and combine four lookups.
- Reverse a 64-bit word (one extra 32-bit swap step).
- See also Chapter 21 ex06 for bit counting with similar masks.

Common wrong answers
--------------------
- Using bin(n)[2:][::-1] without padding to 32 digits.
- Shifting n left instead of the answer.
- Forgetting the final & 0xFFFFFFFF in the mask version, leaving bits above 31.
"""
from __future__ import annotations

MASK32 = 0xFFFFFFFF


def brute_force(n: int) -> int:
    """Format to 32 binary digits, reverse the string, parse it back."""
    return int(f"{n:032b}"[::-1], 2)


def loop(n: int) -> int:
    """Move one bit per round from the right of n to the right of the answer."""
    ans = 0
    for _ in range(32):
        ans = (ans << 1) | (n & 1)
        n >>= 1
    return ans


def solve(n: int) -> int:
    """Swap halves, bytes, nibbles, pairs, then single bits."""
    n = ((n >> 16) | (n << 16)) & MASK32
    n = ((n & 0xFF00FF00) >> 8) | ((n & 0x00FF00FF) << 8)
    n = ((n & 0xF0F0F0F0) >> 4) | ((n & 0x0F0F0F0F) << 4)
    n = ((n & 0xCCCCCCCC) >> 2) | ((n & 0x33333333) << 2)
    n = ((n & 0xAAAAAAAA) >> 1) | ((n & 0x55555555) << 1)
    return n


# Minimal interview version
def minimal(n):
    ans = 0
    for _ in range(32):
        ans, n = ans << 1 | n & 1, n >> 1
    return ans


def main() -> None:
    for n in (0b1011, 1, 0, 2**32 - 1, 43261596, 2**31):
        print(f"n={n:>10} {n:032b} -> {solve(n):032b} = {solve(n)}")
    print(f"string version agrees: {all(brute_force(n) == solve(n) for n in range(0, 2**32, 99991))}")
    print(f"loop version agrees: {loop(43261596) == solve(43261596)}")
    print(f"minimal version: {minimal(43261596)}")
    print(f"reversing twice is identity: {solve(solve(123456789)) == 123456789}")


if __name__ == "__main__":
    main()
