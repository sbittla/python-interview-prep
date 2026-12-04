"""
Exercise 101 — The k-th Symbol of a Self-Rewriting Sequence  [Tier: ◆ Extended]
Chapter 45 · Recursion and backtracking · Intermediate · Pattern: Recursion on the parent (halving) · Target time: 15 min

Problem
-------
Row 1 is the string "0". Each later row is made by rewriting every symbol of the row
above: 0 becomes "01" and 1 becomes "10". So row 2 is "01", row 3 is "0110", row 4 is
"01101001". Row n therefore has 2^(n-1) symbols. Given n and a 1-indexed position k,
return the symbol at that position as an int. (Resembles the well-known "K-th Symbol in
Grammar" problem.)

Examples
--------
>>> solve(1, 1)
0
>>> solve(3, 2)
1
>>> solve(4, 5)
1

Constraints
-----------
- 1 <= n <= 60 and 1 <= k <= 2^(n-1); out-of-range input raises ValueError.

Hidden edge cases
-----------------
- n = 60 means rows of 2^59 symbols: building the row is impossible.
- k = 1 is always 0; k = 2^(n-1) is the parity of n-1.
- The answer does not depend on n at all once k is in range (rows are prefixes of each other).

Hints
-----
1. Symbol k of row n is produced by symbol ceil(k/2) of row n-1.
2. An odd k copies its parent; an even k flips it.
3. Each flip corresponds to a 1-bit of k-1.

Approach ladder
---------------
1. Brute force — build every row as a string. O(2^n) time and space; dead beyond n ~ 25.
2. Recursion on the parent — kth(n, k) = kth(n-1, ceil(k/2)) xor (k is even). O(n) time,
   O(n) recursion depth. We move up because only one path from the root matters.
3. Optimal — unroll the recursion: the number of flips equals the number of 1-bits of k-1,
   so the answer is popcount(k-1) mod 2. O(log k) time, O(1) space, no recursion.

Complexity
----------
Optimal: O(log k) time (one popcount), O(1) space.

Follow-ups
----------
- This is the Thue-Morse sequence; return a whole slice [k, k+m) quickly.
- Change the rewrite rule to 0 -> "011", 1 -> "100" (base 3); what replaces popcount?
- Find the first k where a given window of symbols appears.

Common wrong answers
--------------------
- Building the full row (memory error for large n).
- Using k // 2 instead of (k + 1) // 2 for the parent of a 1-indexed position.
- Flipping on odd k instead of even k.
"""
from __future__ import annotations


def _check(n: int, k: int) -> None:
    if n < 1 or not 1 <= k <= 1 << (n - 1):
        raise ValueError("need n >= 1 and 1 <= k <= 2^(n-1)")


def brute_force(n: int, k: int) -> int:
    """Build every row explicitly (small n only)."""
    _check(n, k)
    row = "0"
    for _ in range(n - 1):
        row = "".join("01" if c == "0" else "10" for c in row)
    return int(row[k - 1])


def recursive(n: int, k: int) -> int:
    """Look at the parent symbol in the row above."""
    _check(n, k)
    if n == 1:
        return 0
    parent = recursive(n - 1, (k + 1) // 2)
    return parent ^ (k % 2 == 0)


def solve(n: int, k: int) -> int:
    """Parity of the number of 1-bits of k-1."""
    _check(n, k)
    return bin(k - 1).count("1") % 2


# Minimal interview version
def minimal(n, k):
    return bin(k - 1).count("1") & 1


def main() -> None:
    for n in range(1, 5):
        print(f"row {n}: {''.join(str(solve(n, k)) for k in range(1, 2 ** (n - 1) + 1))}")
    for n, k in ((1, 1), (3, 2), (4, 5), (60, 2 ** 59), (60, 123_456_789_012)):
        print(f"solve({n}, {k}) = {solve(n, k)}")
    print(f"recursive agrees on row 10: {all(recursive(10, k) == solve(10, k) for k in range(1, 513))}")
    print(f"brute force agrees on row 8: {all(brute_force(8, k) == minimal(8, k) for k in range(1, 129))}")
    try:
        solve(3, 5)
    except ValueError as exc:
        print(f"solve(3, 5) -> ValueError: {exc}")


if __name__ == "__main__":
    main()
