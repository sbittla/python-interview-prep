"""
Exercise 018 — Intersection Keeping Multiplicity            [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Beginner · Pattern: Count the smaller side · Target time: 10 min

Problem
-------
Given two integer lists a and b, return their multiset intersection: each value appears
as many times as it appears in BOTH lists (the minimum of its two counts). Return the
result in the order the values appear in `b` (scan b, take a value while `a` still has
copies of it left). (Resembles the well-known "Intersection of Two Arrays II" problem;
the set version without repeats is a common warm-up.)

Examples
--------
>>> solve([1, 2, 2, 1], [2, 2])
[2, 2]
>>> solve([4, 9, 5], [9, 4, 9, 8, 4])
[9, 4]
>>> solve([1, 1, 1], [1])
[1]

Constraints
-----------
- 0 <= len(a), len(b) <= 10^5
- Values are arbitrary integers.

Hidden edge cases
-----------------
- Either list empty -> [].
- No common values -> [].
- Counts differ ([1, 1, 1] vs [1]) — take the minimum, not the maximum or the sum.
- Using sets loses the multiplicity entirely.

Hints
-----
1. Count one list in a dict; walk the other and "spend" counts.
2. Count the SHORTER list if memory matters — but keep the output order defined by b.

Approach ladder
---------------
1. Brute force — copy a into a list; for each value of b, find and remove it from the
   copy. O(len(a) * len(b)) time.
2. Sort + two pointers — sort both and walk together. O(n log n + m log m) time,
   O(1) extra beyond sorting; output order becomes sorted, not b's order.
3. Optimal — Counter of a, scan b decrementing. O(n + m) time, O(distinct values in a)
   space. We move up because hashing removes the search for each value.

Complexity
----------
Optimal: O(n + m) time, O(k) extra space.

Follow-ups
----------
- Both lists already sorted: two pointers, O(1) extra space.
- `a` is small and `b` is huge on disk: count a, stream b in chunks.
- `b` fits nowhere in memory and neither does `a`: external sort both, then merge.
- Intersection of k lists: `functools.reduce(operator.and_, map(Counter, lists))`.

Common wrong answers
--------------------
- `list(set(a) & set(b))` — drops repeats and the order is arbitrary.
- `[x for x in b if x in a]` — keeps every copy from b and is O(n * m).
- `Counter(a) & Counter(b)` then `.elements()` — right multiset, but the order follows
  first insertion into the Counter, not the scan order of b requested here.
"""
from __future__ import annotations

from collections import Counter


def brute_force(a: list[int], b: list[int]) -> list[int]:
    pool = list(a)
    out = []
    for x in b:
        if x in pool:
            pool.remove(x)
            out.append(x)
    return out


def sorted_two_pointers(a: list[int], b: list[int]) -> list[int]:
    """Same multiset, but returned in sorted order."""
    a, b = sorted(a), sorted(b)
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            i += 1
        elif a[i] > b[j]:
            j += 1
        else:
            out.append(a[i])
            i += 1
            j += 1
    return out


def solve(a: list[int], b: list[int]) -> list[int]:
    """Count a, then spend while scanning b."""
    left = Counter(a)
    out = []
    for x in b:
        if left[x] > 0:
            left[x] -= 1
            out.append(x)
    return out


# Minimal interview version
def minimal(a, b):
    c, out = Counter(a), []
    for x in b:
        if c[x]:
            c[x] -= 1
            out.append(x)
    return out


def main() -> None:
    cases = [([1, 2, 2, 1], [2, 2]), ([4, 9, 5], [9, 4, 9, 8, 4]), ([1, 1, 1], [1]), ([], [1]),
             ([1, 2], [3, 4]), ([-1, 0, -1], [-1, -1, -1, 0])]
    for a, b in cases:
        print(f"{a} & {b} -> {solve(a, b)} (sorted: {sorted_two_pointers(a, b)})")
    print(f"brute force agrees: {all(brute_force(a, b) == solve(a, b) for a, b in cases)}")
    print(f"minimal agrees: {all(minimal(a, b) == solve(a, b) for a, b in cases)}")


if __name__ == "__main__":
    main()
