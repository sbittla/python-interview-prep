"""
Exercise 030 — Fewest Boats for a Rescue                     [Tier: ★ Core]
Chapter 45 · Two pointers · Intermediate · Pattern: Sort + greedy pairing from both ends · Target time: 15 min

Problem
-------
`weights[i]` is the weight of person i. Every boat carries at most two people and at
most `limit` total weight; every single person weighs at most `limit`. Return the
minimum number of boats needed to carry everyone. (Resembles the well-known "Boats to
Save People" problem.)

Examples
--------
>>> solve([1, 2], 3)
1
>>> solve([3, 2, 2, 1], 3)
3
>>> solve([3, 5, 3, 4], 5)
4

Constraints
-----------
- 0 <= len(weights) <= 5 * 10^4
- 1 <= weights[i] <= limit <= 3 * 10^4

Hidden edge cases
-----------------
- Nobody: 0 boats.
- A pair whose total equals `limit` exactly is allowed.
- Everyone weighs `limit`: one boat each.
- Many light people: still at most two per boat, so ceil(n / 2) at best.

Hints
-----
1. Look at the heaviest person. Who is the best partner for them, if anyone?
2. If even the lightest person cannot ride with the heaviest, nobody can.

Approach ladder
---------------
1. Brute force — try every way to pair people up (memoised over a bitmask of who is
   already placed). O(2^n * n) time. Only for tiny n; useful to check the greedy.
2. Optimal — sort; the heaviest remaining person always gets a boat; pair them with the
   lightest remaining person if the pair fits. An exchange argument shows some optimal
   answer makes the same choice. O(n log n) time, O(1) extra space besides the sort.
3. Counting sort variant — weights are bounded by `limit`, so bucket counts replace
   the comparison sort: O(n + limit). Worth it only when limit is small.

Complexity
----------
Optimal: O(n log n) time (O(n + limit) with counting), O(1) extra space.

Follow-ups
----------
- Boats carry up to three people: the greedy no longer works; think DP or matching.
- Return the actual pairings, not just the count.

Common wrong answers
--------------------
- Pairing the heaviest with the next-heaviest (wastes capacity).
- Pairing the two lightest first, which can leave heavy people stranded alone.
- Forgetting the `lo == hi` case: one last person still needs a boat.
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(weights: list[int], limit: int) -> int:
    """Exhaustive pairing over bitmasks (n <= ~14)."""
    n = len(weights)

    @lru_cache(maxsize=None)
    def best(mask: int) -> int:
        if mask == (1 << n) - 1:
            return 0
        i = next(k for k in range(n) if not mask >> k & 1)   # first unplaced person
        mask_i = mask | 1 << i
        result = 1 + best(mask_i)                             # i rides alone
        for j in range(i + 1, n):
            if not mask_i >> j & 1 and weights[i] + weights[j] <= limit:
                result = min(result, 1 + best(mask_i | 1 << j))
        return result

    return best(0)


def solve(weights: list[int], limit: int) -> int:
    """Sort; heaviest takes a boat and brings the lightest along if possible."""
    w = sorted(weights)
    lo, hi = 0, len(w) - 1
    boats = 0
    while lo <= hi:
        if w[lo] + w[hi] <= limit:
            lo += 1
        hi -= 1
        boats += 1
    return boats


def counting_version(weights: list[int], limit: int) -> int:
    """Same greedy over a counting sort: O(n + limit)."""
    counts = [0] * (limit + 1)
    for x in weights:
        counts[x] += 1
    w = [v for v in range(limit + 1) for _ in range(counts[v])]
    return solve(w, limit) if w else 0


# Minimal interview version
def minimal(weights, limit):
    w, i, j, boats = sorted(weights), 0, len(weights) - 1, 0
    while i <= j:
        i += w[i] + w[j] <= limit
        j -= 1
        boats += 1
    return boats


def main() -> None:
    for weights, limit in (([1, 2], 3), ([3, 2, 2, 1], 3), ([3, 5, 3, 4], 5), ([], 4),
                           ([2, 2], 4), ([5, 5, 5], 5), ([1, 1, 1, 1, 1], 10)):
        print(f"weights={weights} limit={limit} -> boats needed: {solve(weights, limit)}")
    sample = [4, 1, 3, 2, 5, 2, 3]
    print(f"brute force agrees: {brute_force(sample, 5) == solve(sample, 5)}")
    print(f"counting version agrees: {counting_version(sample, 5) == solve(sample, 5)}")
    print(f"minimal version: {minimal(sample, 5)}")


if __name__ == "__main__":
    main()
