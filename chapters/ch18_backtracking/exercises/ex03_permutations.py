"""
Exercise 03 — Permutations                         [Tier: ★ Core]
Chapter 18 · Pattern: backtracking (used[] array) · Target time: 10 min

Problem
-------
Given a list of distinct integers, return all of its orderings.

Examples
--------
>>> solve([1, 2, 3])
[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]

Constraints
-----------
- 0 <= len(nums) <= 8
- All values are distinct.

Hints
-----
- Unlike subsets, every position may hold any unused element, so loop from index 0 each time.
- Track which indices are already in the path with a boolean list.
- Record a result only at the leaves (when the path has n elements).

Your task
---------
Implement `brute_force` (itertools), `solve` (used[] array), `solve_swap` (in-place swaps),
`trace`.

Follow-ups
----------
- Duplicates in the input (Exercise 04).
- Next permutation in lexicographic order, in place, O(n).
- k-th permutation without generating the others (factorial number system).
"""
from __future__ import annotations

from itertools import permutations


def brute_force(nums: list[int]) -> list[list[int]]:
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[list[int]]:
    raise NotImplementedError("TODO")


def solve_swap(nums: list[int]) -> list[list[int]]:
    """In-place swap variant: position `first` takes each remaining element in turn."""
    raise NotImplementedError("TODO")


def trace(nums: list[int]) -> list[str]:
    """Recursion tree of solve() as indented lines."""
    raise NotImplementedError("TODO")


def main() -> None:
    print("solve([1, 2, 3])      =", solve([1, 2, 3]))
    print("solve_swap([1, 2, 3]) =", solve_swap([1, 2, 3]))
    print("matches itertools     :", solve([1, 2, 3]) == brute_force([1, 2, 3]))
    print("solve([])             =", solve([]))
    print("count for n=6         =", len(solve(list(range(6)))))
    print("recursion tree for [1, 2, 3]:")
    for line in trace([1, 2, 3]):
        print("  " + line)


if __name__ == "__main__":
    main()
