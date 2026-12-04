"""
Exercise 095 — Place Tutors to Maximise the Average Pass Rate   [Tier: ◆ Extended]
Chapter 45 · Heaps · Intermediate · Pattern: Greedy by marginal gain (max-heap) · Target time: 25 min

Problem
-------
Each class is a pair `(passed, total)` with 0 <= passed <= total and total >= 1. You
have `extra` students who are guaranteed to pass; each one joins exactly one class,
adding 1 to both its passed and total counts. Assign them to maximise the AVERAGE of
the classes' pass ratios and return that maximum average. (Resembles the well-known
"Maximum Average Pass Ratio" problem.)

Examples
--------
>>> round(solve([(1, 2), (3, 5), (2, 2)], 2), 5)
0.78333
>>> round(solve([(2, 4), (3, 9), (4, 5), (2, 10)], 4), 5)
0.53485
>>> solve([(1, 1)], 3)
1.0

Constraints
-----------
- 1 <= number of classes <= 10^5
- 1 <= total <= 10^5; 0 <= extra <= 10^5

Hidden edge cases
-----------------
- A class already at 100% gains nothing from another student.
- extra == 0: just the current average.
- Several students may go to the same class; each later one gains less.

Hints
-----
1. Adding a student to (p, t) raises its ratio by (p + 1) / (t + 1) - p / t, which
   shrinks every time you add one more to the same class (diminishing returns).
2. Because the gains only shrink, it is safe to always give the next student to the
   class with the largest current gain. Keep the gains in a max-heap.

Approach ladder
---------------
1. Brute force — try every way to split `extra` among the classes (stars and bars)
   with exact fractions. Exponential; only for tiny inputs.
2. Linear scan greedy — for each student scan all classes for the largest gain.
   O(extra * c) time, O(1) extra space. Correct but 10^10 steps at the limits.
3. Optimal — the same greedy with a max-heap of (-gain, index). O((c + extra) log c)
   time, O(c) space. We move up because finding the best class drops from O(c) to
   O(log c).

Complexity
----------
Optimal: O((c + extra) log c) time, O(c) space.

Follow-ups
----------
- Each extra student has a cost and you have a budget (knapsack-flavoured).
- Students can be removed as well as added.
- Prove the exchange argument: why does concavity make greedy optimal?

Common wrong answers
--------------------
- Choosing the class with the LOWEST ratio instead of the largest gain.
- Computing the gain once and never refreshing it after adding a student.
- Pushing positive gains into heapq (a min-heap), which hands out the WORST class.
"""
from __future__ import annotations

import heapq
from fractions import Fraction


def _gain(p: int, t: int) -> float:  # keep
    return (p + 1) / (t + 1) - p / t


def brute_force(classes: list[tuple[int, int]], extra: int) -> float:
    """Try every split of `extra` among the classes, using exact fractions."""
    best = None
    c = len(classes)

    def splits(remaining: int, k: int):
        if k == 1:
            yield (remaining,)
            return
        for first in range(remaining + 1):
            for rest in splits(remaining - first, k - 1):
                yield (first,) + rest

    for split in splits(extra, c):
        avg = sum(Fraction(p + s, t + s) for (p, t), s in zip(classes, split)) / c
        best = avg if best is None else max(best, avg)
    return float(best)


def linear_greedy(classes: list[tuple[int, int]], extra: int) -> float:
    """Greedy by largest gain, found with a full scan per student."""
    cur = [list(pt) for pt in classes]
    for _ in range(extra):
        i = max(range(len(cur)), key=lambda j: _gain(*cur[j]))
        cur[i][0] += 1
        cur[i][1] += 1
    return sum(p / t for p, t in cur) / len(cur)


def solve(classes: list[tuple[int, int]], extra: int) -> float:
    """Max-heap of marginal gains; give each student to the best class."""
    heap = [(-_gain(p, t), p, t) for p, t in classes]
    heapq.heapify(heap)
    for _ in range(extra):
        _, p, t = heapq.heappop(heap)
        heapq.heappush(heap, (-_gain(p + 1, t + 1), p + 1, t + 1))
    return sum(p / t for _, p, t in heap) / len(heap)


# Minimal interview version
def minimal(classes, extra):
    g = lambda p, t: (p + 1) / (t + 1) - p / t
    h = [(-g(p, t), p, t) for p, t in classes]
    heapq.heapify(h)
    for _ in range(extra):
        _, p, t = heapq.heappop(h)
        heapq.heappush(h, (-g(p + 1, t + 1), p + 1, t + 1))
    return sum(p / t for _, p, t in h) / len(h)


def main() -> None:
    cases = [
        ([(1, 2), (3, 5), (2, 2)], 2),
        ([(2, 4), (3, 9), (4, 5), (2, 10)], 4),
        ([(1, 1)], 3),
        ([(0, 3), (0, 1)], 0),
        ([(0, 1), (0, 1)], 3),
    ]
    for classes, extra in cases:
        print(f"classes={classes} extra={extra} -> {solve(classes, extra):.5f}")
    big = [(i % 7, 7 + i % 11) for i in range(100_000)]
    print(f"100000 classes, 100000 extra -> {solve(big, 100_000):.5f}")
    agree = all(abs(brute_force(*c) - solve(*c)) < 1e-9 for c in cases)
    print(f"brute force agrees: {agree}")
    print(f"minimal: {minimal(*cases[0]):.5f}")


if __name__ == "__main__":
    main()
