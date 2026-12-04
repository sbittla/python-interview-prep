"""
Exercise 041 — First Bad Build With the Fewest Checks        [Tier: ★ Core]
Chapter 45 · Binary search · Beginner · Pattern: First True of a monotone predicate · Target time: 10 min

Problem
-------
Builds are numbered 1..n. Once a build is bad, every later build is bad too. You are
given a function `is_bad(v)` that is expensive to call. Return the number of the first
bad build, or -1 if every build is good, using as few calls as possible.
(Resembles the well-known "First Bad Version" problem; here "no bad build" is allowed.)
See also: Chapter 11 ex04 (the generic `first_true` helper).

Examples
--------
>>> solve(5, lambda v: v >= 4)
4
>>> solve(1, lambda v: True)
1
>>> solve(3, lambda v: False)
-1

Constraints
-----------
- 0 <= n <= 2^31 - 1
- `is_bad` is monotone: False...False True...True.
- At most ceil(log2(n + 1)) + 1 calls.

Hidden edge cases
-----------------
- Every build bad: answer 1.
- No build bad: -1 (you must not report n + 1 or n).
- n == 0: -1 without any call.
- n near 2^31: `(lo + hi) // 2` is fine in Python, but in fixed-width languages
  write `lo + (hi - lo) // 2`.

Hints
-----
1. Keep the invariant "the answer is in [lo, hi]" where hi = n + 1 means "none".
2. If mid is bad, the answer is mid or earlier; otherwise it is after mid.

Approach ladder
---------------
1. Brute force — check builds 1, 2, 3, ... until one is bad. O(n) calls.
2. Optimal — binary search on [1, n + 1) for the first True. O(log n) calls, O(1)
   space. The half-open range lets "no bad build" fall out naturally as n + 1.

Complexity
----------
Optimal: O(log n) calls to is_bad, O(1) space.

Follow-ups
----------
- Unknown n (builds keep coming): gallop 1, 2, 4, 8, ... to find an upper bound first
  (see exercise 046).
- Two independent bad flags: binary search each.

Common wrong answers
--------------------
- `while lo <= hi` with `hi = mid` (infinite loop when lo == hi).
- Returning lo without checking it is in 1..n when no build is bad.
- Calling is_bad(mid) twice per iteration, doubling the cost.
"""
from __future__ import annotations

from typing import Callable


class BuildChecker:
    """Simulated expensive oracle: counts how often it is called."""

    def __init__(self, first_bad: int | None) -> None:
        self.first_bad = first_bad
        self.calls = 0

    def __call__(self, v: int) -> bool:
        self.calls += 1
        return self.first_bad is not None and v >= self.first_bad


def brute_force(n: int, is_bad: Callable[[int], bool]) -> int:
    for v in range(1, n + 1):
        if is_bad(v):
            return v
    return -1


def solve(n: int, is_bad: Callable[[int], bool]) -> int:
    """First True on the half-open range [1, n + 1)."""
    lo, hi = 1, n + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if is_bad(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo if lo <= n else -1


# Minimal interview version
def minimal(n, is_bad):
    lo, hi = 1, n + 1
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if is_bad(mid) else (mid + 1, hi)
    return lo if lo <= n else -1


def main() -> None:
    for n, first in ((5, 4), (1, 1), (3, None), (0, None), (10, 1), (10, 10), (2**31 - 1, 1_702_766_719)):
        checker = BuildChecker(first)
        found = solve(n, checker)
        print(f"n={n} first_bad={first}: found {found}, calls used: {checker.calls}")
    linear, fast = BuildChecker(700), BuildChecker(700)
    same = brute_force(1000, linear) == solve(1000, fast)
    print(f"n=1000 first_bad=700: brute force agrees: {same}, calls used: {linear.calls} vs {fast.calls}")
    print(f"minimal version: {minimal(1000, BuildChecker(700))}")


if __name__ == "__main__":
    main()
