"""
Exercise 07 — Quick Sort and Partition Schemes                     [Tier: ★ Core]
Chapter 11 · Pattern: partition around a pivot · Target time: 25 min

Problem
-------
(a) Implement in-place quick sort with a random pivot (Lomuto partition).
(b) Implement Hoare partition and a quick sort that uses it.
(c) Implement three-way (Dutch national flag) partition and use it to sort a
list containing only 0s, 1s and 2s in one pass ("sort colours").

Examples
--------
>>> solve([3, 6, 1, 8, 2, 9, 2])
[1, 2, 2, 3, 6, 8, 9]
>>> sort_colors([2, 0, 2, 1, 1, 0])
[0, 0, 1, 1, 2, 2]

Constraints
-----------
- 0 <= len(nums) <= 10^5. Values may repeat heavily.

Hints
-----
- Lomuto: pivot at a[hi]; i marks the end of the "< pivot" block.
- Random pivot: swap a random element into a[hi] before partitioning.
- Hoare: two indices move towards each other; recurse on [lo, p] and [p + 1, hi].
- 3-way: regions < | == | unknown | >; after swapping with gt, do not advance i.

Wrong-but-tempting
------------------
- Hoare partition followed by recursing on (lo, p - 1) and (p + 1, hi) as in
  Lomuto: Hoare does NOT put the pivot at index p, so a[p] is never sorted
  into place (see wrong_hoare_split).
- Pivot = first element with no randomisation: sorted input gives n levels of
  recursion, O(n^2) time and a RecursionError for large n in CPython.
- In the 3-way loop, advancing i after swapping with gt: the value that came
  from the right is never examined.

Follow-ups
----------
- Quick sort is not stable. Why? Partition swaps jump elements past equals.
- Worst-case guarantee? Introsort (quick sort that falls back to heap sort).
- Recurse on the smaller side first and loop on the larger to bound the stack
  at O(log n) even in bad cases.
"""
from __future__ import annotations

import random


def naive_quick_sort(nums: list) -> list:
    raise NotImplementedError("TODO")


def partition_lomuto(a: list, lo: int, hi: int) -> int:
    """Pivot = a[hi]. After the call: a[lo:p] < pivot, a[p] == pivot, a[p+1:hi+1] >= pivot.
    Invariant during the loop: a[lo:i] < pivot and a[i:j] >= pivot."""
    raise NotImplementedError("TODO")


def quick_sort_lomuto(a: list, lo: int = 0, hi: int | None = None,
                      rng: random.Random | None = None) -> None:
    raise NotImplementedError("TODO")


def partition_hoare(a: list, lo: int, hi: int) -> int:
    """Pivot = middle value. Returns j such that a[lo..j] <= pivot <= a[j+1..hi].
    The pivot is NOT necessarily at index j."""
    raise NotImplementedError("TODO")


def quick_sort_hoare(a: list, lo: int = 0, hi: int | None = None) -> None:
    raise NotImplementedError("TODO")


def wrong_hoare_split(a: list, lo: int = 0, hi: int | None = None) -> None:
    """Wrong-but-tempting: Lomuto-style recursion bounds after a Hoare partition."""
    if hi is None:
        hi = len(a) - 1
    if lo < hi:
        p = partition_hoare(a, lo, hi)
        wrong_hoare_split(a, lo, p - 1)      # bug: a[p] is not the pivot's final slot
        wrong_hoare_split(a, p + 1, hi)


def partition_3way(a: list, lo: int, hi: int, pivot) -> tuple[int, int]:
    """Dutch national flag. Afterwards a[lo:lt] < pivot, a[lt:gt+1] == pivot, a[gt+1:hi+1] > pivot.
    Invariant: a[lo:lt] < p, a[lt:i] == p, a[i:gt+1] unknown, a[gt+1:hi+1] > p."""
    raise NotImplementedError("TODO")


def quick_sort_3way(a: list, lo: int = 0, hi: int | None = None,
                    rng: random.Random | None = None) -> None:
    raise NotImplementedError("TODO")


def sort_colors(nums: list[int]) -> list[int]:
    raise NotImplementedError("TODO")


def solve(nums: list) -> list:
    raise NotImplementedError("TODO")


def main() -> None:
    data = [3, 6, 1, 8, 2, 9, 2]
    a = list(data)
    p = partition_lomuto(a, 0, len(a) - 1)
    print(f"Lomuto partition of {data} around pivot {data[-1]}: {a}, pivot index {p}")
    b = list(data)
    j = partition_hoare(b, 0, len(b) - 1)
    print(f"Hoare partition of {data} around pivot {data[len(data) // 2]}: {b}, split after {j}")
    c = [2, 1, 2, 3, 2, 0, 2]
    lt, gt = partition_3way(c, 0, len(c) - 1, 2)
    print(f"3-way partition of [2, 1, 2, 3, 2, 0, 2] around 2: {c}, equal block [{lt}..{gt}]")
    rng = random.Random(42)
    sample = [rng.randint(0, 50) for _ in range(15)]
    print("sample:", sample)
    x = list(sample); quick_sort_lomuto(x)
    y = list(sample); quick_sort_hoare(y)
    print("lomuto :", x)
    print("hoare  :", y)
    print("3-way  :", solve(sample))
    print("naive  :", naive_quick_sort(sample))
    print("all agree with sorted():", x == y == solve(sample) == sorted(sample))
    w = [2, 3, 1]; wrong_hoare_split(w)
    print("wrong_hoare_split([2, 3, 1]):", w)
    print("sort colours:", sort_colors([2, 0, 2, 1, 1, 0]))
    print("all equal:", solve([7] * 6), " empty:", solve([]), " one:", solve([4]))
    big_sorted = list(range(3000))
    z = list(big_sorted); quick_sort_lomuto(z)
    print("sorted input of 3000 with random pivot ok:", z == big_sorted)


if __name__ == "__main__":
    main()
