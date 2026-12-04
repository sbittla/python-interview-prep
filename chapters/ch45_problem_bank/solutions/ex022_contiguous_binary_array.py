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

Approach ladder
---------------
1. Brute force — every start, extend with a running balance. O(n^2) time, O(1) space.
2. Optimal — running balance and a dict balance -> first index seen (seeded 0 -> -1).
   O(n) time, O(n) space. We move up because equal balances identify balanced spans
   directly.
3. Array instead of dict — balances range over [-n, n], so a list of size 2n + 1 works
   too (same complexity, smaller constant).

Complexity
----------
Optimal: O(n) time, O(n) extra space.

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
    best: tuple[int, int] | None = None
    for i in range(len(bits)):
        balance = 0
        for j in range(i, len(bits)):
            balance += 1 if bits[j] else -1
            if balance == 0 and (best is None or j - i > best[1] - best[0]):
                best = (i, j)
    return best


def brute_force(bits: list[int]) -> int:
    span = brute_force_span(bits)
    return 0 if span is None else span[1] - span[0] + 1


def longest_span(bits: list[int]) -> tuple[int, int] | None:
    first = {0: -1}
    balance = 0
    best: tuple[int, int] | None = None
    for j, b in enumerate(bits):
        balance += 1 if b else -1
        if balance in first:
            i = first[balance] + 1
            if best is None or j - i > best[1] - best[0]:
                best = (i, j)
        else:
            first[balance] = j
    return best


def solve(bits: list[int]) -> int:
    """Running balance with the first index of each balance value."""
    first = {0: -1}
    balance = best = 0
    for j, b in enumerate(bits):
        balance += 1 if b else -1
        if balance in first:
            best = max(best, j - first[balance])
        else:
            first[balance] = j
    return best


# Minimal interview version
def minimal(bits):
    first, bal, best = {0: -1}, 0, 0
    for j, b in enumerate(bits):
        bal += 2 * b - 1
        best = max(best, j - first.setdefault(bal, j))
    return best


def main() -> None:
    cases = [[0, 1], [0, 1, 0], [0, 0, 1, 0, 0, 0, 1, 1], [], [1, 1, 1], [1, 0, 1, 0, 1, 1, 0, 0],
             [0, 0, 0, 1]]
    for bits in cases:
        print(f"{bits} -> {solve(bits)}, span {longest_span(bits)}")
    print(f"brute force agrees: {all(brute_force_span(c) == longest_span(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
