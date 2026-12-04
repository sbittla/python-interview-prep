"""
Exercise 01 — Subsets (power set)                  [Tier: ★ Core]
Chapter 18 · Pattern: backtracking (start index) · Target time: 10 min

Problem
-------
Given a list of distinct integers, return every subset of it (the power set). Inside a subset the
elements keep their input order. The order of the subsets in the result does not matter.

Examples
--------
>>> sorted(solve([1, 2, 3]))
[[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
>>> solve([])
[[]]

Constraints
-----------
- 0 <= len(nums) <= 12
- All values are distinct.

Hints
-----
- Each element is either in or out, so there are 2**n subsets.
- Backtracking with a start index: record the current path, then try extending it with every
  later index.
- Record a copy (path[:]) — otherwise every stored subset aliases the same list.

Your task
---------
Implement `brute_force` (bitmask), `solve` (start-index backtracking), `trace` (the recursion tree
as indented lines).

Follow-ups
----------
- The input contains duplicates (Exercise 02).
- Only subsets of size k (Exercise 05).
- Yield subsets lazily with a generator instead of building a list.
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> list[list[int]]:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[list[int]]:
    raise NotImplementedError("TODO")


def trace(nums: list[int]) -> list[str]:
    """Return the recursion tree of solve() as indented lines (one line per call)."""
    raise NotImplementedError("TODO")


def main() -> None:
    print("solve([1, 2, 3])       =", solve([1, 2, 3]))
    print("brute_force([1, 2, 3]) =", brute_force([1, 2, 3]))
    print("same set of subsets    :", sorted(solve([1, 2, 3])) == sorted(brute_force([1, 2, 3])))
    print("solve([])              =", solve([]))
    print("count for n=10         =", len(solve(list(range(10)))))
    print("recursion tree for [1, 2, 3] (each line is one call = one subset):")
    for line in trace([1, 2, 3]):
        print("  " + line)


if __name__ == "__main__":
    main()
