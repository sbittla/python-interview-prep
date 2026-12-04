"""
Exercise 14 — Practice Set: Peak, Integer Square Root, Median of Two Sorted Lists
                                                                   [Tier: ◆ Extended]
Chapter 11 · Pattern: binary search on an implicit monotonic property · Target time: 40 min

Problem
-------
(a) Peak element: in a list where neighbours differ, return the index of any
element strictly greater than its neighbours (treat out-of-bounds as -infinity).
(b) Integer square root: return floor(sqrt(x)) for x >= 0 without math.sqrt.
(c) Find the duplicate: a list of n + 1 integers drawn from 1..n has exactly one
value repeated (possibly several times). Find it without modifying the list
and with O(1) extra space.
(d) Median of two sorted lists in O(log(min(m, n))). This is `solve`.

Examples
--------
>>> find_peak([1, 2, 3, 1])
2
>>> int_sqrt(8)
2
>>> find_duplicate([1, 3, 4, 2, 2])
2
>>> solve([1, 3], [2])
2.0
>>> solve([1, 2], [3, 4])
2.5

Constraints
-----------
- (d) 0 <= m, n and m + n >= 1.

Hints
-----
- (a) Compare nums[mid] with nums[mid + 1]: climbing means a peak lies right.
- (b) Search for the first y with y * y > x in [0, x + 1].
- (c) Binary search on the VALUE v: count how many elements are <= v (pigeonhole).
- (d) Binary-search how many elements i to take from the SHORTER list;
  j = half - i come from the other. Use +/-infinity for empty sides.

Wrong-but-tempting
------------------
- (a) Comparing nums[mid] with nums[mid - 1] and moving the wrong way, or
  reading nums[mid + 1] with a closed loop `while lo <= hi` (index error at
  the end).
- (b) Searching [0, x // 2]: wrong for x = 1 (floor(sqrt(1)) = 1 > 0).
- (d) Binary searching the LONGER list: j = half - i can go negative.

Follow-ups
----------
- k-th smallest of two sorted lists: same partition idea, or discard k/2 per step.
- Peak in a 2D grid: binary search on columns + column maximum, O(m log n).
"""
from __future__ import annotations

from bisect import bisect_right


def find_peak(nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def int_sqrt(x: int) -> int:
    raise NotImplementedError("TODO")


def find_duplicate(nums: list[int]) -> int:
    raise NotImplementedError("TODO")


def brute_force(a: list[int], b: list[int]) -> float:
    raise NotImplementedError("TODO")


def median_two_pointers(a: list[int], b: list[int]) -> float:
    """Rung 2: walk a merge only up to the middle. O(m + n) time, O(1) space."""
    raise NotImplementedError("TODO")


def median_by_counting(a: list[int], b: list[int]) -> float:
    """Cross-check: k-th smallest by binary search over candidate VALUES,
    counting with bisect_right. O((m + n) log(m + n)) because of the set/sort."""
    raise NotImplementedError("TODO")


def solve(a: list[int], b: list[int]) -> float:
    raise NotImplementedError("TODO")


def main() -> None:
    for nums in ([1, 2, 3, 1], [1, 2, 1, 3, 5, 6, 4], [5], [3, 2, 1], [1, 2, 3]):
        print(f"peak index of {nums}: {find_peak(nums)}")
    print("int_sqrt:", {x: int_sqrt(x) for x in (0, 1, 2, 3, 4, 8, 9, 15, 16, 10**12)})
    for nums in ([1, 3, 4, 2, 2], [3, 1, 3, 4, 2], [2, 2, 2, 2, 2]):
        print(f"duplicate in {nums}: {find_duplicate(nums)}")
    pairs = [([1, 3], [2]), ([1, 2], [3, 4]), ([], [1]), ([2], []), ([1, 2, 3], [4, 5, 6, 7, 8]),
             ([0, 0], [0, 0]), ([-5, 3, 6, 12, 15], [-12, -10, -6, -3, 4, 10])]
    for a, b in pairs:
        print(f"median {a} + {b}: partition={solve(a, b)} two-ptr={median_two_pointers(a, b)} "
              f"counting={median_by_counting(a, b)} merge={brute_force(a, b)}")


if __name__ == "__main__":
    main()
