"""
Exercise 01 — Classic Binary Search with Loop Invariants          [Tier: ★ Core]
Chapter 11 · Pattern: binary search (exact match) · Target time: 10 min

Problem
-------
Given a list of integers sorted in non-decreasing order and a target value,
return the index of the target, or -1 if it is absent. Your solution must run
in O(log n) time. Write it twice: once with a closed interval [lo, hi] and once
with a half-open interval [lo, hi), and be able to state the loop invariant of each.

Examples
--------
>>> solve([-3, 0, 4, 7, 9, 12], 7)
3
>>> solve([-3, 0, 4, 7, 9, 12], 5)
-1
>>> solve([], 1)
-1

Constraints
-----------
- 0 <= len(nums) <= 10^5, nums sorted ascending, values distinct.
- If values repeat, any matching index is acceptable (see Exercise 02 for first/last).

Hints
-----
- Closed form: lo, hi = 0, len(nums) - 1 and loop while lo <= hi.
- Half-open form: hi = len(nums), loop while lo < hi, and set hi = mid (not mid - 1).
- Before coding, write the invariant: "if target is present it is in ...".
- Exponential search: double hi while nums[hi] < target, then search [hi // 2, hi].

Wrong-but-tempting
------------------
- Closed interval but `while lo < hi`: the last one-element interval is never
  examined, so solve([5], 5) returns -1 (see wrong_closed_lt).
- Closed interval with `hi = mid` instead of `hi = mid - 1`: when lo == hi the
  interval never shrinks and the loop spins forever.
- Starting `hi = len(nums)` in the closed form: nums[mid] can read past the end.
- Copying `mid = (lo + hi) / 2` from another language: `/` returns a float in
  Python; use `//`. In C/Java with 32-bit ints, lo + hi can overflow, hence
  the habit `lo + (hi - lo) // 2` (see mid_int32).

Follow-ups
----------
- Return the insertion point instead of -1 (lower bound, Exercise 02).
- What if the list is huge and stored on disk? (Same algorithm; reads are the cost.)
- What if the size is unknown (an infinite stream sorted ascending)? Exponential
  search: double hi until nums[hi] >= target, then binary search in [hi/2, hi].
"""
from __future__ import annotations

import ctypes


def brute_force(nums: list[int], target: int) -> int:
    raise NotImplementedError("TODO")


def search_recursive(nums: list[int], target: int, lo: int = 0, hi: int | None = None) -> int:
    raise NotImplementedError("TODO")


def solve(nums: list[int], target: int) -> int:
    """Closed interval [lo, hi]. Invariant: target, if present, is in nums[lo..hi]."""
    raise NotImplementedError("TODO")


def search_half_open(nums: list[int], target: int) -> int:
    """Half-open interval [lo, hi). Invariant: target, if present, is in nums[lo:hi]."""
    raise NotImplementedError("TODO")


def wrong_closed_lt(nums: list[int], target: int) -> int:
    """Wrong-but-tempting: closed interval [lo, hi] with a half-open loop test."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:                    # bug: skips the final lo == hi candidate
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def mid_int32(lo: int, hi: int) -> tuple[int, int]:
    """What (lo + hi) // 2 and lo + (hi - lo) // 2 give with C 32-bit int arithmetic."""
    naive = ctypes.c_int32(lo + hi).value // 2        # wraps around like C int
    safe = lo + ctypes.c_int32(hi - lo).value // 2
    return naive, safe


def exponential_search(nums: list[int], target: int) -> int:
    """For 'unknown size' variants: grow the bound, then binary search inside it."""
    raise NotImplementedError("TODO")


def trace(nums: list[int], target: int) -> list[str]:
    """Return a dry-run trace of the closed-interval search (for the book)."""
    raise NotImplementedError("TODO")


def main() -> None:
    nums = [-3, 0, 4, 7, 9, 12, 15, 20]
    print("nums:", nums)
    for t in (7, -3, 20, 5, 100, -10):
        results = (brute_force(nums, t), search_recursive(nums, t), solve(nums, t),
                   search_half_open(nums, t), exponential_search(nums, t))
        print(f"target={t:>4}: brute/recursive/closed/half-open/exponential = {results}")
    print("empty list:", solve([], 1), search_half_open([], 1))
    print("single element hit/miss:", solve([5], 5), solve([5], 4))
    print("wrong_closed_lt on [5], 5:", wrong_closed_lt([5], 5), "(should be 0)")
    print("all duplicates [2,2,2,2] find 2 -> some index:", solve([2, 2, 2, 2], 2))
    lo, hi = 2_000_000_000, 2_100_000_000
    print("Python mid of 2.0e9 and 2.1e9:", (lo + hi) // 2)
    print("C int32 naive / safe mid:", mid_int32(lo, hi))
    print("\nTrace for target 9:")
    for line in trace(nums, 9):
        print("  " + line)
    print("Trace for target 5:")
    for line in trace(nums, 5):
        print("  " + line)


if __name__ == "__main__":
    main()
