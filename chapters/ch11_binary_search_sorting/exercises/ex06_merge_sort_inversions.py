"""
Exercise 06 — Merge Sort and Counting Inversions                   [Tier: ★ Core]
Chapter 11 · Pattern: divide and conquer / merge step · Target time: 25 min

Problem
-------
(a) Implement merge sort (top-down and bottom-up). It must be stable.
(b) An inversion is a pair of indices i < j with nums[i] > nums[j]. Count the
inversions of a list in O(n log n). (The count measures "how unsorted" a list
is; it is also the number of swaps bubble/insertion sort performs.)

Examples
--------
>>> solve([5, 2, 4, 6, 1, 3])
[1, 2, 3, 4, 5, 6]
>>> count_inversions([2, 4, 1, 3, 5])
3

Constraints
-----------
- 0 <= len(nums) <= 10^5.

Hints
-----
- merge: two indices, take from the left on ties (<=) to stay stable.
- Bottom-up: merge runs of width 1, 2, 4, ... in a loop.
- Inversions: when right[j] is taken while left[i:] remains, right[j] is smaller
  than ALL len(left) - i remaining left items.
- Insertion sort's number of shifts equals the number of inversions.

Wrong-but-tempting
------------------
- `left[i] < right[j]` in the merge: equal keys are taken from the RIGHT
  first, so the sort is no longer stable and, when counting, equal pairs are
  counted as inversions (see wrong_strict_less: [1, 1] reports 1).
- `inv += 1` instead of `inv += len(left) - i`: counts one inversion per
  jump instead of one per item jumped over.

Follow-ups
----------
- Why is merge sort stable? On ties we take from the LEFT half first (<=).
- Sorting a linked list: bottom-up merge sort needs only O(1) extra space
  there (top-down uses O(log n) stack) (Ch. 13).
- External sort (data larger than memory): sort chunks, then k-way merge with a heap.
- Count of smaller numbers after self: same merge trick, tracking original indices.
"""
from __future__ import annotations


def _identity(x):
    return x


def merge(left: list, right: list, key=_identity) -> list:
    raise NotImplementedError("TODO")


def solve(nums: list, key=_identity) -> list:
    """Top-down merge sort. Returns a new list. O(n log n) time, O(n) space,
    recursion depth about log2(n) (17 for n = 10^5)."""
    raise NotImplementedError("TODO")


def merge_sort_bottom_up(nums: list) -> list:
    """Iterative: merge runs of width 1, 2, 4, ... No recursion depth issues."""
    raise NotImplementedError("TODO")


def merge_sort_trace(nums: list, depth: int = 0, lines: list[str] | None = None) -> list:
    """Same algorithm, recording each split and merge for the book's diagram."""
    raise NotImplementedError("TODO")


def brute_force_inversions(nums: list) -> int:
    raise NotImplementedError("TODO")


def insertion_inversions(nums: list) -> int:
    """Rung 2: every shift in insertion sort undoes exactly one inversion. O(n^2) worst."""
    raise NotImplementedError("TODO")


def count_inversions(nums: list) -> int:
    raise NotImplementedError("TODO")


def wrong_strict_less(nums: list) -> int:
    """Wrong-but-tempting: '<' in the merge counts equal pairs as inversions."""
    def sort_count(a: list) -> tuple[list, int]:
        if len(a) <= 1:
            return list(a), 0
        mid = len(a) // 2
        left, inv_l = sort_count(a[:mid])
        right, inv_r = sort_count(a[mid:])
        out, i, j, inv = [], 0, 0, inv_l + inv_r
        while i < len(left) and j < len(right):
            if left[i] < right[j]:       # bug: ties go to the right half
                out.append(left[i])
                i += 1
            else:
                out.append(right[j])
                inv += len(left) - i
                j += 1
        out.extend(left[i:])
        out.extend(right[j:])
        return out, inv

    return sort_count(nums)[1]


def main() -> None:
    data = [38, 27, 43, 3, 9, 82, 10]
    lines: list[str] = []
    result = merge_sort_trace(data, lines=lines)
    print("\n".join(lines))
    print("sorted:", result)
    print("bottom-up:", merge_sort_bottom_up(data))
    print("empty / one:", solve([]), solve([7]))
    # stability: sort records by grade only; equal grades keep input order
    records = [("dee", 2), ("ann", 1), ("bob", 2), ("cat", 1)]
    by_grade = solve(records, key=lambda r: r[1])
    print("stable order by grade:", [name for name, _ in by_grade])
    for arr in ([2, 4, 1, 3, 5], [5, 4, 3, 2, 1], [1, 2, 3], [1, 1, 1], [3, 1, 3, 1], []):
        print(f"inversions {arr}: merge={count_inversions(arr)} brute={brute_force_inversions(arr)}"
              f" insertion={insertion_inversions(arr)}"
              f" strict-less(wrong)={wrong_strict_less(arr)}")


if __name__ == "__main__":
    main()
