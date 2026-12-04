"""
Exercise 033 — Best Calm Stretch for a Moody Shopkeeper       [Tier: ◆ Extended]
Chapter 45 · Sliding window · Beginner · Pattern: Fixed-size window over a "gain" array · Target time: 15 min

Problem
-------
A shop is open for n minutes. customers[i] people arrive in minute i, and grumpy[i] is
1 if the shopkeeper is grumpy in that minute (those customers leave unhappy) or 0 if not.
Once per day the shopkeeper can stay calm for `calm` consecutive minutes, which turns
every grumpy minute inside that stretch into a happy one. Return the largest possible
number of happy customers and the earliest start minute that achieves it.
(Resembles the well-known "Grumpy Bookstore Owner" problem; returning the start minute
is the twist.)

Examples
--------
>>> solve([1, 0, 1, 2, 1, 1, 7, 5], [0, 1, 0, 1, 0, 1, 0, 1], 3)
(16, 5)
>>> solve([1], [0], 1)
(1, 0)
>>> solve([4, 10, 10], [1, 1, 0], 2)
(24, 0)

Constraints
-----------
- 1 <= n == len(customers) == len(grumpy) <= 10^5
- 0 <= customers[i] <= 1000, grumpy[i] in {0, 1}
- 0 <= calm <= 10^5 (calm may exceed n)

Hidden edge cases
-----------------
- calm == 0: nothing changes; the start minute is 0.
- calm >= n: everybody is happy; the stretch starts at minute 0.
- Never grumpy: every window gains 0, so the earliest start (0) wins.
- Ties between windows: report the earliest start.

Hints
-----
1. Customers in non-grumpy minutes are happy no matter what. Count them once.
2. What the calm stretch adds is customers[i] * grumpy[i] summed over the window. That
   is a fixed-size window sum over a "gain" array.

Approach ladder
---------------
1. Brute force — for every start, recount every minute's happiness from scratch.
   O(n^2) time (O(n * calm) with care).
2. Prefix sums of gain — the window gain is one subtraction. O(n) time, O(n) space.
3. Optimal — base happiness + a running window sum over gain[i] = customers[i] *
   grumpy[i]; update the best with a strict > so ties keep the earliest start. O(n)
   time, O(1) extra space.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- The shopkeeper can use two separate calm stretches (best window in the prefix plus
  best window in the suffix, combined at every split point).
- Calm stretches of length at most `calm`: still the full length, since gains are
  non-negative. Why?

Common wrong answers
--------------------
- Adding the window's total customers instead of only the grumpy ones (counts the
  already-happy customers twice).
- Sliding from index 0 with an empty window and reading customers[i - calm] at negative
  indices (Python silently wraps around).
- Not clamping calm to n, so the first window is never "full" and nothing is recorded.
"""
from __future__ import annotations


def _happy(customers: list[int], grumpy: list[int], start: int, calm: int) -> int:
    return sum(c for i, (c, g) in enumerate(zip(customers, grumpy)) if not g or start <= i < start + calm)


def brute_force(customers: list[int], grumpy: list[int], calm: int) -> tuple[int, int]:
    """Recount the whole day for every start; O(n^2)."""
    starts = range(max(1, len(customers) - calm + 1))
    best = max(starts, key=lambda s: (_happy(customers, grumpy, s, calm), -s))
    return _happy(customers, grumpy, best, calm), best


def prefix_gain(customers: list[int], grumpy: list[int], calm: int) -> tuple[int, int]:
    """Prefix sums over the gain array; O(n) space."""
    n = len(customers)
    calm = min(calm, n)
    base = sum(c for c, g in zip(customers, grumpy) if not g)
    pre = [0]
    for c, g in zip(customers, grumpy):
        pre.append(pre[-1] + c * g)
    best_gain, best_start = -1, 0
    for s in range(n - calm + 1):
        if pre[s + calm] - pre[s] > best_gain:
            best_gain, best_start = pre[s + calm] - pre[s], s
    return base + best_gain, best_start


def solve(customers: list[int], grumpy: list[int], calm: int) -> tuple[int, int]:
    """Base happiness + best fixed-size window over gain; earliest start on ties."""
    n = len(customers)
    calm = min(calm, n)
    base = sum(c for c, g in zip(customers, grumpy) if not g)
    window = sum(customers[i] * grumpy[i] for i in range(calm))
    best_gain, best_start = window, 0
    for i in range(calm, n):
        window += customers[i] * grumpy[i] - customers[i - calm] * grumpy[i - calm]
        if window > best_gain:               # strict: keep the earliest start
            best_gain, best_start = window, i - calm + 1
    return base + best_gain, best_start


# Minimal interview version
def minimal(customers, grumpy, calm):
    calm = min(calm, len(customers))
    gain = [c * g for c, g in zip(customers, grumpy)]
    base = sum(customers) - sum(gain)
    cur = best = sum(gain[:calm])
    start = 0
    for i in range(calm, len(gain)):
        cur += gain[i] - gain[i - calm]
        if cur > best:
            best, start = cur, i - calm + 1
    return base + best, start


def main() -> None:
    cases = [
        ([1, 0, 1, 2, 1, 1, 7, 5], [0, 1, 0, 1, 0, 1, 0, 1], 3),
        ([1], [0], 1),
        ([4, 10, 10], [1, 1, 0], 2),
        ([3, 5, 2], [1, 1, 1], 0),
        ([3, 5, 2], [1, 0, 1], 9),
        ([2, 2, 2, 2], [0, 0, 0, 0], 2),
        ([5, 1, 1, 5], [1, 0, 0, 1], 1),
    ]
    for customers, grumpy, calm in cases:
        happy, start = solve(customers, grumpy, calm)
        print(f"customers={customers} grumpy={grumpy} calm={calm} -> happy={happy}, start minute={start}")
    sample_c, sample_g = [6, 0, 3, 9, 1, 4, 4, 8, 2], [1, 0, 1, 1, 0, 1, 1, 1, 0]
    ok = all(brute_force(sample_c, sample_g, k) == solve(sample_c, sample_g, k) for k in range(0, 11))
    print(f"brute force agrees: {ok}")
    ok = all(prefix_gain(sample_c, sample_g, k) == solve(sample_c, sample_g, k) for k in range(0, 11))
    print(f"prefix gains agree: {ok}")
    print(f"minimal version: {minimal(sample_c, sample_g, 3)}")


if __name__ == "__main__":
    main()
