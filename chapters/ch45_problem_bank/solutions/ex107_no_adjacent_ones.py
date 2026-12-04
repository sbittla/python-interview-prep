"""
Exercise 107 — Binary Strings Without Two Adjacent Ones       [Tier: ★ Core]
Chapter 45 · Dynamic programming · Beginner · Pattern: 1D DP with a "last symbol" state · Target time: 15 min

Problem
-------
Count the binary strings of length n that never contain "11" (two 1s next to each
other). The empty string counts as one string of length 0. Return the exact count.
See also: Chapter 19 ex01 (climbing stairs) — the same recurrence in disguise; here the
state is "what did I write last?".

Examples
--------
>>> solve(1)
2
>>> solve(3)
5
>>> solve(0)
1

Constraints
-----------
- 0 <= n <= 10^4 (the answer has about 0.7n bits; Python ints are exact).

Hidden edge cases
-----------------
- n = 0 returns 1 (the empty string), not 0.
- n = 1 returns 2 ("0" and "1").
- Large n: the value is huge; no modulus is asked, so do not apply one.

Hints
-----
1. Let end0(i) and end1(i) count valid strings of length i ending in 0 and in 1.
2. A 0 can follow anything; a 1 can only follow a 0.
3. Only the previous length matters, so two numbers suffice.

Approach ladder
---------------
1. Brute force — enumerate all 2^n strings and reject those containing "11".
   O(n * 2^n) time, O(n) space.
2. Memoised recursion — ways(i, last) = ways(i+1, 0) + (ways(i+1, 1) if last == 0).
   O(n) states, O(1) work each: O(n) time, O(n) space plus O(n) recursion depth (breaks
   CPython's recursion limit for n of a few thousand).
3. Tabulated — fill end0[i], end1[i] for i = 1..n. O(n) time, O(n) space, no recursion.
4. Space-optimised — keep only the previous pair. O(n) time, O(1) numbers. We move up
   because each row depends only on the row before. (The answer is Fibonacci(n + 2).)

Complexity
----------
Optimal: O(n) big-int additions, O(1) stored values.

Follow-ups
----------
- Forbid k consecutive 1s instead of 2 (state = length of the current run of 1s).
- Answer modulo 10^9+7 for n up to 10^18 (2x2 matrix power, O(log n)).
- Count the integers in [0, N] whose binary form has no adjacent 1s (digit DP).

Common wrong answers
--------------------
- Returning 0 for n = 0.
- Counting strings without "00" instead of "11" (same numbers, wrong reasoning — explain the state).
- Off-by-one: returning Fibonacci(n) or Fibonacci(n + 1).
"""
from __future__ import annotations

from functools import lru_cache
from itertools import product


def brute_force(n: int) -> int:
    """Enumerate all 2^n strings."""
    return sum("11" not in "".join(bits) for bits in product("01", repeat=n))


def memoised(n: int) -> int:
    """ways(i, last): strings completing positions i..n-1 after writing `last`."""

    @lru_cache(maxsize=None)
    def ways(i: int, last: int) -> int:
        if i == n:
            return 1
        total = ways(i + 1, 0)
        if last == 0:
            total += ways(i + 1, 1)
        return total

    return ways(0, 0)


def tabulated(n: int) -> int:
    """end0[i], end1[i] = valid strings of length i ending in 0 / 1."""
    if n == 0:
        return 1
    end0 = [0] * (n + 1)
    end1 = [0] * (n + 1)
    end0[1] = end1[1] = 1
    for i in range(2, n + 1):
        end0[i] = end0[i - 1] + end1[i - 1]
        end1[i] = end0[i - 1]
    return end0[n] + end1[n]


def solve(n: int) -> int:
    """Rolling pair: O(1) stored values."""
    if n == 0:
        return 1
    end0, end1 = 1, 1
    for _ in range(n - 1):
        end0, end1 = end0 + end1, end0
    return end0 + end1


# Minimal interview version
def minimal(n):
    a, b = 1, 2  # counts for length 0 and 1
    for _ in range(n):
        a, b = b, a + b
    return a


def main() -> None:
    print("n : count")
    for n in range(0, 11):
        print(f"{n:2}: {solve(n)}")
    big = solve(10_000)
    print(f"n = 10000: {len(str(big))} digits, last six = {big % 10**6:06d}")
    print(f"brute force agrees n<=14: {all(brute_force(n) == solve(n) for n in range(15))}")
    print(f"memoised/tabulated/minimal agree n<=300: "
          f"{all(memoised(n) == tabulated(n) == minimal(n) == solve(n) for n in range(301))}")


if __name__ == "__main__":
    main()
