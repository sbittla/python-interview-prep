"""
Exercise 022 — Longest Balanced Binary Subarray             [Tier: ★ Core]
Chapter 45 · Hash maps and sets · Intermediate · Pattern: Prefix balance + first-index map · Target time: 20 min

Problem
-------
`bits` contains only 0s and 1s. Return the length of the longest contiguous subarray
with as many 0s as 1s, and from `longest_span` the (start, end) inclusive indices of the
leftmost such subarray (None if there is none).
(Resembles the well-known "Contiguous Array" problem.)
See also: Chapter 10 ex10 (subarray sum equals k) — this is the same prefix-sum + hash map
idea after mapping 0 -> -1, but asking for the LONGEST span, so the map stores the FIRST
index of each prefix value instead of a count.

Examples
--------
>>> solve([0, 1])
2
>>> solve([0, 1, 0])
2
>>> solve([0, 0, 1, 0, 0, 0, 1, 1])
6

Constraints
-----------
- 0 <= len(bits) <= 10^5
- bits[i] is 0 or 1.

Hidden edge cases
-----------------
- The balanced span starts at index 0: the map must be seeded with {0: -1}.
- All zeros or all ones: answer 0.
- Updating the map on every occurrence (last index) instead of keeping the first one
  shortens the span.

Hints
-----
1. Replace 0 with -1; a balanced span is a span whose sum is 0.
2. A span (i, j] sums to 0 exactly when prefix[i] == prefix[j]. For the LONGEST span you
   want the earliest i with each prefix value.

Follow-ups
----------
- Count balanced subarrays instead (store counts, as in Chapter 10 ex10).
- Three symbols 0/1/2 with equal counts: key the map on (c1 - c0, c2 - c0).
- Longest subarray where 1s outnumber 0s (monotonic stack or sorted prefix tricks).

Common wrong answers
--------------------
- Forgetting the seed {0: -1}, missing spans that start at index 0.
- Overwriting the stored index each time the balance repeats.
- Counting zeros and ones with a sliding window — the condition is not monotonic, so a
  window cannot decide when to shrink.
"""
from __future__ import annotations


def brute_force_span(bits: list[int]) -> tuple[int, int] | None:
    raise NotImplementedError("TODO")


def brute_force(bits: list[int]) -> int:
    raise NotImplementedError("TODO")


def longest_span(bits: list[int]) -> tuple[int, int] | None:
    raise NotImplementedError("TODO")


def solve(bits: list[int]) -> int:
    """Running balance with the first index of each balance value."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(bits):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [[0, 1], [0, 1, 0], [0, 0, 1, 0, 0, 0, 1, 1], [], [1, 1, 1], [1, 0, 1, 0, 1, 1, 0, 0],
             [0, 0, 0, 1]]
    for bits in cases:
        print(f"{bits} -> {solve(bits)}, span {longest_span(bits)}")
    print(f"brute force agrees: {all(brute_force_span(c) == longest_span(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
