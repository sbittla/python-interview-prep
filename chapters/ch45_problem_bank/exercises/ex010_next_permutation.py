"""
Exercise 010 — Next Lexicographic Arrangement               [Tier: ★ Core]
Chapter 45 · Arrays and strings · Intermediate · Pattern: Suffix scan + swap + reverse · Target time: 20 min

Problem
-------
Rearrange `nums` in place into the next arrangement in lexicographic order. If it is
already the largest arrangement, wrap around to the smallest (sorted ascending). Use
O(1) extra space. The function returns None. Values may repeat.
(Resembles the well-known "Next Permutation" problem.)
See also: Chapter 18 ex03 (generating all permutations), where this is a listed follow-up.

Examples
--------
>>> a = [1, 2, 3]; solve(a); a
[1, 3, 2]
>>> a = [3, 2, 1]; solve(a); a
[1, 2, 3]
>>> a = [1, 1, 5]; solve(a); a
[1, 5, 1]

Constraints
-----------
- 0 <= len(nums) <= 100
- 0 <= nums[i] <= 100

Hidden edge cases
-----------------
- Duplicates: [1, 5, 1] -> [5, 1, 1]; the pivot search must use strict `<` and the
  swap partner search strict `>` or you produce the same arrangement or skip one.
- Already the last arrangement: wrap to ascending order.
- Length 0 or 1: unchanged.

Hints
-----
1. Scan from the right for the first index i with nums[i] < nums[i + 1]. Everything
   right of i is non-increasing — it is the largest arrangement of those values.
2. Swap nums[i] with the rightmost element bigger than it, then make the suffix as
   small as possible. Since it is still non-increasing, reversing sorts it.

Follow-ups
----------
- Previous permutation (mirror every comparison).
- The k-th permutation of 1..n directly via the factorial number system.
- Next greater number with the same digits (same algorithm on the digit list, then
  check for 32-bit overflow).

Common wrong answers
--------------------
- Sorting the suffix (O(n log n)) instead of reversing it — correct but misses the insight.
- Swapping with the FIRST larger element on the right instead of the rightmost larger one.
- Forgetting the wrap-around case (no pivot found -> reverse everything).
"""
from __future__ import annotations

from itertools import permutations


def brute_force(nums: list[int]) -> None:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> None:
    """Pivot from the right, swap with the rightmost larger value, reverse the suffix."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(nums):
    raise NotImplementedError("TODO")


def main() -> None:
    for start in ([1, 2, 3], [3, 2, 1], [1, 1, 5], [1, 5, 1], [2], []):
        a = list(start)
        solve(a)
        print(f"next after {start} -> {a}")
    a = [1, 2, 2, 3]
    walk = []
    for _ in range(13):
        walk.append("".join(map(str, a)))
        solve(a)
    print(f"walk from 1223: {' '.join(walk)}")
    ok = True
    for start in ([1, 2, 3], [3, 2, 1], [1, 1, 5], [2, 3, 1, 3]):
        a, b, c = list(start), list(start), list(start)
        solve(a)
        brute_force(b)
        minimal(c)
        ok &= a == b == c
    print(f"brute force and minimal agree: {ok}")


if __name__ == "__main__":
    main()
