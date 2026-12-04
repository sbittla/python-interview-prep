"""
Exercise 026 — Merge Two Sorted Arrays In Place             [Tier: ★ Core]
Chapter 45 · Two pointers · Beginner · Pattern: Write from the back · Target time: 10 min

Problem
-------
`first` has length m + n: its first m values are sorted and the last n slots are
placeholders. `second` holds n sorted values. Merge `second` into `first` so that
`first` becomes one sorted list of length m + n. Modify `first` in place and return
None; use O(1) extra space. (Resembles the well-known "Merge Sorted Array" problem.)

Examples
--------
>>> a = [1, 2, 3, 0, 0, 0]; solve(a, 3, [2, 5, 6], 3); a
[1, 2, 2, 3, 5, 6]
>>> a = [0]; solve(a, 0, [1], 1); a
[1]

Constraints
-----------
- len(first) == m + n, len(second) == n, 0 <= m, n <= 10^4
- Values are integers; placeholders may hold any value (often 0).

Hidden edge cases
-----------------
- m == 0: every slot comes from `second` (placeholders may look like real zeros).
- n == 0: nothing to do; `first` must stay unchanged.
- All of `second` smaller than all of `first`: the whole first part shifts right.
- Duplicates across the two lists.

Hints
-----
1. Writing from the front overwrites values you still need. Where is there free space?
2. Once `second` is exhausted you can stop: the rest of `first` is already in place.

Approach ladder
---------------
1. Brute force — copy `second` into the tail and sort. O((m+n) log(m+n)) time.
   Easy, but throws away the sortedness.
2. Copy then merge forward — copy the first m values aside and merge front to back.
   O(m+n) time but O(m) extra space.
3. Optimal — three pointers from the back (end of real data in `first`, end of
   `second`, write position). The write pointer never overtakes unread data, so nothing
   is lost. O(m+n) time, O(1) space.

Complexity
----------
Optimal: O(m + n) time, O(1) extra space.

Follow-ups
----------
- Merge k sorted lists (use a heap; see the Heaps section of this bank).
- Merge when `first` has its free space at the front instead of the back.

Common wrong answers
--------------------
- Looping only while both pointers are valid and forgetting leftover values in `second`.
- Copying leftovers of `first` (unnecessary) but not of `second` (required).
- Returning a new list: the caller's list is unchanged.
"""
from __future__ import annotations


def brute_force(first: list[int], m: int, second: list[int], n: int) -> None:
    """Drop `second` into the free tail and sort."""
    first[m:] = second[:n]
    first.sort()


def copy_then_merge(first: list[int], m: int, second: list[int], n: int) -> None:
    """Merge front to back from a copy of the real prefix (O(m) extra space)."""
    head = first[:m]
    i = j = 0
    for w in range(m + n):
        if j >= n or (i < m and head[i] <= second[j]):
            first[w] = head[i]
            i += 1
        else:
            first[w] = second[j]
            j += 1


def solve(first: list[int], m: int, second: list[int], n: int) -> None:
    """Fill from the back: the larger tail value goes into the last free slot."""
    i, j, w = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and first[i] > second[j]:
            first[w] = first[i]
            i -= 1
        else:
            first[w] = second[j]
            j -= 1
        w -= 1


# Minimal interview version
def minimal(a, m, b, n):
    while n:
        if m and a[m - 1] > b[n - 1]:
            a[m + n - 1] = a[m - 1]; m -= 1
        else:
            a[m + n - 1] = b[n - 1]; n -= 1


def main() -> None:
    cases = [
        ([1, 2, 3, 0, 0, 0], 3, [2, 5, 6], 3),
        ([4, 5, 6, 0, 0, 0], 3, [1, 2, 3], 3),
        ([0, 0], 0, [-1, 7], 2),
        ([1, 2], 2, [], 0),
        ([2, 2, 0, 0], 2, [2, 2], 2),
    ]
    for first, m, second, n in cases:
        before = list(first)
        solve(first, m, second, n)
        print(f"merge {before[:m]} + {second} -> {first}")
    a1, a2, a3 = [1, 3, 5, 0, 0], [1, 3, 5, 0, 0], [1, 3, 5, 0, 0]
    brute_force(a1, 3, [2, 4], 2)
    copy_then_merge(a2, 3, [2, 4], 2)
    minimal(a3, 3, [2, 4], 2)
    print(f"brute force / copy-merge / minimal agree: {a1 == a2 == a3 == [1, 2, 3, 4, 5]}")


if __name__ == "__main__":
    main()
