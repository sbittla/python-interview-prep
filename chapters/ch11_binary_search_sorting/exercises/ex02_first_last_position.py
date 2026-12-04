"""
Exercise 02 — First and Last Position (Lower/Upper Bound)         [Tier: ★ Core]
Chapter 11 · Pattern: binary search boundaries / bisect · Target time: 15 min

Problem
-------
A sorted list may contain duplicates. Return [first, last], the first and last
indices at which target appears, or [-1, -1] if it does not appear. Also write
lower_bound (first index with nums[i] >= x) and upper_bound (first index with
nums[i] > x) by hand, and show they agree with bisect_left / bisect_right.

Examples
--------
>>> solve([1, 2, 2, 2, 5, 7], 2)
[1, 3]
>>> solve([1, 2, 2, 2, 5, 7], 4)
[-1, -1]
>>> lower_bound([1, 2, 2, 2, 5, 7], 4), upper_bound([1, 2, 2, 2, 5, 7], 2)
(4, 4)

Constraints
-----------
- 0 <= len(nums) <= 10^5, sorted non-decreasing.
- O(log n) time required.

Hints
-----
- lower_bound: if nums[mid] < x the boundary is right of mid, else keep mid (hi = mid).
- upper_bound differs from lower_bound by one character.
- first = lower_bound(target); check it is in range AND equals target.
- last = upper_bound(target) - 1. Count = upper - lower.

Wrong-but-tempting
------------------
- Mixing `<` and `<=`: lower_bound tests nums[mid] < x, upper_bound tests
  nums[mid] <= x. Swapping them silently returns the other boundary.
- Forgetting the `first == len(nums)` check: nums[first] raises IndexError
  when target is larger than every element (see wrong_no_bounds_check).
- Rung 2 looks O(log n) but is O(n) on [x, x, ..., x].

Follow-ups
----------
- Count occurrences in O(log n): upper_bound - lower_bound.
- Search insert position: lower_bound.
- Largest element <= x (floor): upper_bound(x) - 1; smallest >= x (ceiling): lower_bound(x).
- With a key function (Python 3.10+: bisect(..., key=...)).
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right


def brute_force(nums: list[int], target: int) -> list[int]:
    raise NotImplementedError("TODO")


def expand_from_hit(nums: list[int], target: int) -> list[int]:
    """Rung 2: find any hit, then walk outwards. O(log n + k)."""
    raise NotImplementedError("TODO")


def lower_bound(nums: list[int], x: int) -> int:
    """First index i with nums[i] >= x (len(nums) if none). Same as bisect_left."""
    raise NotImplementedError("TODO")


def upper_bound(nums: list[int], x: int) -> int:
    """First index i with nums[i] > x (len(nums) if none). Same as bisect_right."""
    raise NotImplementedError("TODO")


def solve(nums: list[int], target: int) -> list[int]:
    raise NotImplementedError("TODO")


def wrong_no_bounds_check(nums: list[int], target: int) -> list[int]:
    """Wrong-but-tempting: reads nums[first] before checking first < len(nums)."""
    first = lower_bound(nums, target)
    if nums[first] != target:                 # IndexError when target > max(nums)
        return [-1, -1]
    return [first, upper_bound(nums, target) - 1]


def solve_bisect(nums: list[int], target: int) -> list[int]:
    raise NotImplementedError("TODO")


def count_occurrences(nums: list[int], target: int) -> int:
    raise NotImplementedError("TODO")


def floor_ceiling(nums: list[int], x: int) -> tuple[int | None, int | None]:
    """Largest value <= x and smallest value >= x (None when absent)."""
    raise NotImplementedError("TODO")


def main() -> None:
    nums = [1, 2, 2, 2, 5, 7, 7, 9]
    print("nums:", nums)
    print(f"{'x':>3} {'lower':>5} {'bisect_left':>11} {'upper':>5} {'bisect_right':>12}")
    for x in (0, 1, 2, 4, 7, 9, 10):
        print(f"{x:>3} {lower_bound(nums, x):>5} {bisect_left(nums, x):>11} "
              f"{upper_bound(nums, x):>5} {bisect_right(nums, x):>12}")
    for t in (2, 7, 4, 1, 9):
        print(f"first/last of {t}: solve={solve(nums, t)} bisect={solve_bisect(nums, t)} "
              f"brute={brute_force(nums, t)} expand={expand_from_hit(nums, t)} "
              f"count={count_occurrences(nums, t)}")
    print("floor/ceiling of 6:", floor_ceiling(nums, 6))
    print("floor/ceiling of 0:", floor_ceiling(nums, 0))
    print("floor/ceiling of 10:", floor_ceiling(nums, 10))
    print("all equal [3,3,3,3]:", solve([3, 3, 3, 3], 3))
    print("empty:", solve([], 3))
    try:
        wrong_no_bounds_check(nums, 10)
    except IndexError as e:
        print("wrong_no_bounds_check(nums, 10): IndexError:", e)
    # bisect with key= (Python 3.10+): find the first record whose age >= 30
    people = [("ana", 22), ("bo", 30), ("cy", 30), ("di", 41)]
    i = bisect_left(people, 30, key=lambda p: p[1])
    print("first person aged >= 30:", people[i])


if __name__ == "__main__":
    main()
