"""
Exercise 09 — Counting Sort and Bucket Sort                        [Tier: ◆ Extended]
Chapter 11 · Pattern: non-comparison sorting / bucketing by key · Target time: 20 min

Problem
-------
(a) Sort integers whose range (max - min) is small, in O(n + k) time, where
k = max - min + 1. Negative values must work.
(b) Stable counting sort of records by a small integer key (the building block
of radix sort).
(c) Bucket sort floats uniformly spread in [0, 1).
(d) Interview application: return the k most frequent values, ties broken by
smaller value, using frequency buckets instead of a full sort.

Examples
--------
>>> solve([4, -1, 2, 4, 0, -1])
[-1, -1, 0, 2, 4, 4]
>>> top_k_frequent([1, 1, 1, 2, 2, 3], 2)
[1, 2]

Constraints
-----------
- Counting sort is sensible when k = O(n). With k = 10^9 it is a disaster.

Hints
-----
- Counting sort: counts has max - min + 1 slots; index with x - min.
- Stable version: an exclusive prefix sum of counts gives each key's first slot.
- Bucket sort: bucket index int(v * n_buckets), clamped; sort each small bucket.
- Top-k frequent: bucket values by frequency (index 0..n) and read from high to low.

Wrong-but-tempting
------------------
- Indexing counts[x] without subtracting min(nums): a negative x does not
  raise, it silently counts into counts[-1], counts[-2], ... (Python negative
  indexing), so [2, -1, 0] "sorts" to [0, 2, 2] (see wrong_no_offset).
- Placing records right to left with starting slots (or left to right with
  end slots): the result is sorted but no longer stable, which breaks radix sort.
- Bucket index int(v * n_buckets) for v == 1.0 is out of range; clamp it.

Follow-ups
----------
- Bucket sort worst case: everything lands in one bucket -> cost of the inner sort.
- Top-k frequent with a heap is O(n log k); the bucket version is O(n) when
  any tie order is acceptable. The deterministic "smaller value first"
  tie-break here sorts inside each bucket it reads: O(n + d log d) worst case
  for d distinct values (e.g. all frequencies equal).
- Sort characters of a string by frequency: same bucket idea.
"""
from __future__ import annotations

from collections import Counter


def solve(nums: list[int]) -> list[int]:
    """Simple counting sort with offset for negatives. O(n + k)."""
    raise NotImplementedError("TODO")


def wrong_no_offset(nums: list[int]) -> list[int]:
    """Wrong-but-tempting: no offset for negatives; negative indices wrap silently."""
    if not nums:
        return []
    counts = [0] * (max(nums) + 1)
    for x in nums:
        counts[x] += 1                        # bug: x < 0 writes near the END of counts
    out = []
    for value, c in enumerate(counts):
        out.extend([value] * c)
    return out


def counting_sort_stable(records: list, key, k: int) -> list:
    """Stable sort of records by key(record) in range [0, k)."""
    raise NotImplementedError("TODO")


def bucket_sort(values: list[float], n_buckets: int | None = None) -> list[float]:
    """For floats in [0, 1). Expected O(n) when values are spread uniformly."""
    raise NotImplementedError("TODO")


def top_k_frequent(nums: list[int], k: int) -> list[int]:
    raise NotImplementedError("TODO")


def main() -> None:
    data = [4, -1, 2, 4, 0, -1, 3]
    print("counting sort:", solve(data), "| matches sorted():", solve(data) == sorted(data))
    lo = min(data)
    counts = [0] * (max(data) - lo + 1)
    for x in data:
        counts[x - lo] += 1
    print("count array (value: count):", {v + lo: c for v, c in enumerate(counts)})
    print("wrong_no_offset([2, -1, 0]):", wrong_no_offset([2, -1, 0]))
    students = [("ann", 2), ("bob", 0), ("cat", 2), ("dan", 1), ("eve", 0)]
    print("stable by grade:", counting_sort_stable(students, key=lambda r: r[1], k=3))
    vals = [0.78, 0.17, 0.39, 0.26, 0.72, 0.94, 0.21, 0.12, 0.23, 0.68]
    print("bucket sort:", bucket_sort(vals))
    print("top 2 frequent:", top_k_frequent([1, 1, 1, 2, 2, 3], 2))
    print("top 2 frequent with tie:", top_k_frequent([5, 5, 7, 7, 9], 2))
    print("edge cases:", solve([]), solve([3]), solve([2, 2, 2]), bucket_sort([]))


if __name__ == "__main__":
    main()
