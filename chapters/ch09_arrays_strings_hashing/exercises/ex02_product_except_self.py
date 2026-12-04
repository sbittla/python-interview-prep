"""
Exercise 02 — Product of Array Except Self               [Tier: ★ Core]
Chapter 09 · Pattern: prefix/suffix passes · Target time: 20 min

Problem
-------
Given a list of integers nums, return a list out where out[i] is the product of
every element of nums except nums[i]. Do not use division (the input may contain
zeros) and aim for O(n) time.

Examples
--------
>>> solve([1, 2, 3, 4])
[24, 12, 8, 6]
>>> solve([2, 0, 5])
[0, 10, 0]

Constraints
-----------
- 2 <= len(nums) <= 10**5
- Python ints do not overflow, but the "no division" rule still holds.

Hints
-----
- Split 'everything except i' into two parts that do not include i.
- Each part can be built incrementally; can the output list hold one part while you add the other?
- with_division: what changes when the input has no zeros, one zero, or more?

Follow-ups
----------
- Why not division? Zeros, and in fixed-width languages, precision/overflow.
- Can you do it with O(1) extra space? (Yes — the output list does not count.)
- Same idea: "sum except self", "max of everything except i" (prefix/suffix max).
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> list[int]:
    raise NotImplementedError("TODO")


def wrong_plain_division(nums: list[int]) -> list[int]:
    """Wrong-but-tempting: total // x crashes as soon as nums contains a 0."""
    total = 1
    for x in nums:
        total *= x
    return [total // x for x in nums]


def with_division(nums: list[int]) -> list[int]:
    """The tempting O(n) shortcut, made correct by counting zeros."""
    raise NotImplementedError("TODO")


def solve(nums: list[int]) -> list[int]:
    raise NotImplementedError("TODO")


def main() -> None:
    for case in [[1, 2, 3, 4], [2, 0, 5], [0, 0, 3], [-1, 1, 0, -3, 3], [5, 7]]:
        print(f"{case!s:<18} -> {solve(case)}  agree={solve(case) == brute_force(case) == with_division(case)}")
    try:
        wrong_plain_division([2, 0, 5])
    except ZeroDivisionError as exc:
        print("plain-division(wrong) on [2, 0, 5]: ZeroDivisionError:", exc)


if __name__ == "__main__":
    main()
