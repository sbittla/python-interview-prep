"""
Exercise 08 — Heap Sort                                            [Tier: ★ Core]
Chapter 11 · Pattern: binary heap in an array · Target time: 20 min

Problem
-------
Sort a list in place in O(n log n) worst-case time using O(1) extra space by
building a max-heap inside the list and repeatedly moving the maximum to the end.
Write sift_down and build_max_heap yourself; then show the heapq shortcut.

Examples
--------
>>> solve([4, 10, 3, 5, 1])
[1, 3, 4, 5, 10]

Constraints
-----------
- 0 <= len(nums) <= 10^5.

Hints
-----
- Children of i are 2i + 1 and 2i + 2.
- build_max_heap: sift_down every internal node from len(a) // 2 - 1 DOWN to 0.
- Sort: swap a[0] with a[end], then sift_down(a, 0, end) on the shrunken heap.
- heapq is a min-heap: heapify, then pop n times.

Wrong-but-tempting
------------------
- Building the heap with sift_down from the ROOT forwards (i = 0, 1, 2, ...):
  a large value deep in the tree can only rise once per sift, so the result
  is not a heap (see wrong_build_forward: [1..7] ends with 3 at the root).
- sift_down over the whole list instead of the shrinking prefix a[:end]: the
  already-sorted tail is pulled back into the heap.
- Using a min-heap and swapping the root to the end: the list comes out descending.

Follow-ups
----------
- Why is building a heap O(n), not O(n log n)? Most nodes are near the bottom
  and sift down only a little: sum over heights h of (n / 2^(h+1)) * h = O(n).
- Children of index i are 2i+1 and 2i+2; parent is (i-1)//2.
- In practice quick sort / Timsort beat heap sort (cache locality), but heap
  sort's worst-case guarantee is why introsort falls back to it.
"""
from __future__ import annotations

import heapq


def sift_down(a: list, i: int, size: int) -> None:
    """Move a[i] down until both children are <= it (max-heap), within a[:size]."""
    raise NotImplementedError("TODO")


def build_max_heap(a: list) -> None:
    raise NotImplementedError("TODO")


def wrong_build_forward(a: list) -> None:
    """Wrong-but-tempting: sift down from the root first."""
    for i in range(len(a) // 2):              # bug: should run from len(a)//2 - 1 down to 0
        sift_down(a, i, len(a))


def heap_sort_in_place(a: list, trace: list[str] | None = None) -> None:
    raise NotImplementedError("TODO")


def heap_sort_heapq(nums: list) -> list:
    raise NotImplementedError("TODO")


def selection_sort_max(nums: list) -> list:
    raise NotImplementedError("TODO")


def is_max_heap(a: list) -> bool:
    return all(a[(i - 1) // 2] >= a[i] for i in range(1, len(a)))


def solve(nums: list) -> list:
    raise NotImplementedError("TODO")


def main() -> None:
    data = [4, 10, 3, 5, 1]
    a = list(data)
    trace: list[str] = []
    heap_sort_in_place(a, trace)
    print("input:", data)
    print("\n".join(trace))
    print("result:", a)
    b = [3, 9, 2, 1, 4, 5]
    build_max_heap(b)
    print("build_max_heap([3, 9, 2, 1, 4, 5]):", b, "valid heap:", is_max_heap(b))
    w = [1, 2, 3, 4, 5, 6, 7]
    wrong_build_forward(w)
    print("wrong_build_forward([1..7]):", w, "valid heap:", is_max_heap(w))
    sample = [9, -2, 7, 7, 0, 15, -8, 3]
    print("in-place :", solve(sample))
    print("heapq    :", heap_sort_heapq(sample))
    print("selection:", selection_sort_max(sample))
    print("edge cases:", solve([]), solve([1]), solve([2, 1]), solve([5, 5, 5]))


if __name__ == "__main__":
    main()
