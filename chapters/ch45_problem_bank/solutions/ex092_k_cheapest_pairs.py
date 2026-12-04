"""
Exercise 092 — K Cheapest Pairs From Two Sorted Lists      [Tier: ★ Core]
Chapter 45 · Heaps · Intermediate · Pattern: Lazy frontier heap · Target time: 20 min

Problem
-------
Two lists `a` and `b` are sorted in non-decreasing order. A pair takes one element
from each, `(a[i], b[j])`, and costs a[i] + b[j]. Return the `k` cheapest pairs in
order of cost; ties go to the smaller i, then the smaller j. If there are fewer than k
pairs, return all of them. (Resembles the well-known "Find K Pairs with Smallest Sums"
problem, with a fixed tie-break so the answer is unique.)

Examples
--------
>>> solve([1, 7, 11], [2, 4, 6], 3)
[(1, 2), (1, 4), (1, 6)]
>>> solve([1, 1, 2], [1, 2, 3], 2)
[(1, 1), (1, 1)]
>>> solve([1, 2], [3], 5)
[(1, 3), (2, 3)]

Constraints
-----------
- 0 <= len(a), len(b) <= 10^5
- -10^9 <= values <= 10^9
- 0 <= k <= 10^4

Hidden edge cases
-----------------
- Either list empty, or k == 0: return [].
- k larger than len(a) * len(b).
- Duplicate values produce equal-cost pairs; the (i, j) tie-break decides the order.

Hints
-----
1. Arrange the pairs as a grid: row i, column j. Each row is sorted, each column is
   sorted.
2. The next cheapest pair is always the "next unused column" of some row. Keep one
   candidate per row in a heap.

Approach ladder
---------------
1. Brute force — build all len(a) * len(b) pairs and sort. O(nm log(nm)) time and
   O(nm) space: 10^10 pairs at the limits.
2. Optimal — seed the heap with (a[i] + b[0], i, 0) for the first min(k, len(a))
   rows; each pop of (i, j) pushes (i, j + 1). The heap never holds more than k
   entries. O(k log k) time, O(k) space. We move up because we only ever touch the
   k pairs we output plus one frontier entry per row.

Complexity
----------
Optimal: O(k log k) time (plus O(min(k, n)) seeding), O(k) space.

Follow-ups
----------
- The k-th smallest pair sum only (binary search on the sum + two-pointer count).
- Three sorted lists (frontier of (i, j, l) with a seen set).
- Lists arrive as iterators: pull values lazily as columns are needed.

Common wrong answers
--------------------
- Pushing both (i + 1, j) and (i, j + 1) without a seen set, creating duplicates.
- Seeding every row of a 10^5-long list when k is small.
- Forgetting k may exceed the number of pairs, then popping from an empty heap.
"""
from __future__ import annotations

import heapq


def brute_force(a: list[int], b: list[int], k: int) -> list[tuple[int, int]]:
    """All pairs, sorted by (cost, i, j)."""
    pairs = sorted((x + y, i, j) for i, x in enumerate(a) for j, y in enumerate(b))
    return [(a[i], b[j]) for _, i, j in pairs[:k]]


def solve(a: list[int], b: list[int], k: int) -> list[tuple[int, int]]:
    """One frontier entry per row; popping (i, j) exposes (i, j + 1)."""
    if not a or not b or k <= 0:
        return []
    heap = [(a[i] + b[0], i, 0) for i in range(min(k, len(a)))]
    heapq.heapify(heap)
    out = []
    while heap and len(out) < k:
        _, i, j = heapq.heappop(heap)
        out.append((a[i], b[j]))
        if j + 1 < len(b):
            heapq.heappush(heap, (a[i] + b[j + 1], i, j + 1))
    return out


# Minimal interview version
def minimal(a, b, k):
    if not a or not b:
        return []
    h = [(x + b[0], i, 0) for i, x in enumerate(a[:k])]
    heapq.heapify(h)
    res = []
    while h and len(res) < k:
        _, i, j = heapq.heappop(h)
        res.append((a[i], b[j]))
        if j + 1 < len(b):
            heapq.heappush(h, (a[i] + b[j + 1], i, j + 1))
    return res


def main() -> None:
    cases = [
        ([1, 7, 11], [2, 4, 6], 3),
        ([1, 1, 2], [1, 2, 3], 2),
        ([1, 2], [3], 5),
        ([], [1, 2], 2),
        ([1, 2], [1, 2], 0),
        ([-5, 0, 5], [-5, 0, 5], 4),
    ]
    for a, b, k in cases:
        print(f"a={a} b={b} k={k} -> {solve(a, b, k)}")
    big = list(range(100_000))
    print(f"two lists of 100000, k=5 -> {solve(big, big, 5)}")
    print(f"brute force agrees: {all(brute_force(*c) == solve(*c) for c in cases)}")
    print(f"minimal: {minimal([1, 7, 11], [2, 4, 6], 3)}")


if __name__ == "__main__":
    main()
