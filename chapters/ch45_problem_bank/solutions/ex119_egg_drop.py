"""
Exercise 119 — Fewest Drops to Find the Breaking Floor         [Tier: ◆ Extended]
Chapter 45 · Dynamic programming · Advanced · Pattern: Minimax DP, then invert the question · Target time: 40 min

Problem
-------
A building has floors 1..f. There is an unknown threshold floor h (0 <= h <= f): an egg
dropped from any floor above h breaks, and from h or below it survives and can be reused.
You have e identical eggs. Return the minimum number of drops that guarantees you can
determine h in the worst case. (Resembles the well-known "Super Egg Drop" problem.)

Examples
--------
>>> solve(1, 2)
2
>>> solve(2, 6)
3
>>> solve(3, 14)
4

Constraints
-----------
- 1 <= e <= 100; 0 <= f <= 10^4 for the DP rungs. The optimal rung costs O(e * answer),
  so it also handles f = 10^18 when e is large enough for the answer to be small
  (with 2 eggs the answer is about sqrt(2f), so keep f <= 10^12 there).

Hidden edge cases
-----------------
- f = 0: zero drops (h must be 0).
- e = 1: you must scan floor by floor, so f drops.
- Many eggs (e >= log2(f + 1)): binary search is optimal, about ceil(log2(f + 1)).
- 2 eggs, 100 floors: 14 — the classic puzzle.

Hints
-----
1. Drop from floor x with e eggs and f floors: if it breaks you face (e - 1, x - 1), else
   (e, f - x). You pay 1 + the worse of the two; choose x to minimise that.
2. Invert the question: with m drops and e eggs, how many floors can you fully resolve?
   covered(m, e) = covered(m - 1, e - 1) + covered(m - 1, e) + 1.
3. Increase m until covered(m, e) >= f.

Approach ladder
---------------
1. Brute force — the minimax recursion over every x, without caching. Exponential;
   only f <= 12 or so.
2. Memoised — cache drops(e, f). O(e * f) states, O(f) choices each: O(e f^2) time,
   O(e f) space. (A binary search over x, using monotonicity, gives O(e f log f).)
3. Tabulated — dp[eggs][floors] filled for eggs = 1..e. Same O(e f^2) time, O(e f) space.
4. Optimal — the inverted DP: one array covered[0..e] updated once per drop count m
   (iterate eggs downwards). O(e * m) time where m <= f is the answer (m ~ log f for
   many eggs), O(e) space. We move up because asking "how many floors can m drops cover?"
   removes the inner minimax loop entirely.

Complexity
----------
Optimal: O(e * answer) time, O(e) space.

Follow-ups
----------
- Print the drop strategy for 2 eggs and 100 floors (14, 27, 39, ...).
- Eggs with a cost: minimise expected rather than worst-case drops.
- Why is covered(m, 2) = m(m+1)/2? Relate it to the 2-egg puzzle.

Common wrong answers
--------------------
- Plain binary search with 2 eggs (fails when the first egg breaks early).
- Using max instead of min over x (or min instead of max over the two outcomes).
- Off-by-one on floors: there are f + 1 possible answers for h (0..f).
"""
from __future__ import annotations

from functools import lru_cache


def brute_force(e: int, f: int) -> int:
    """Minimax recursion, no cache (tiny f only)."""
    if f == 0:
        return 0
    if e == 1:
        return f
    return 1 + min(max(brute_force(e - 1, x - 1), brute_force(e, f - x)) for x in range(1, f + 1))


def memoised(e: int, f: int) -> int:
    @lru_cache(maxsize=None)
    def drops(eggs: int, floors: int) -> int:
        if floors == 0:
            return 0
        if eggs == 1:
            return floors
        return 1 + min(max(drops(eggs - 1, x - 1), drops(eggs, floors - x)) for x in range(1, floors + 1))

    return drops(e, f)


def tabulated(e: int, f: int) -> int:
    """dp[eggs][floors], O(e f^2)."""
    dp = [[0] * (f + 1) for _ in range(e + 1)]
    for floors in range(f + 1):
        dp[1][floors] = floors
    for eggs in range(2, e + 1):
        for floors in range(1, f + 1):
            dp[eggs][floors] = 1 + min(max(dp[eggs - 1][x - 1], dp[eggs][floors - x]) for x in range(1, floors + 1))
    return dp[e][f]


def solve(e: int, f: int) -> int:
    """covered[j] = floors resolvable with the current number of drops and j eggs."""
    covered = [0] * (e + 1)
    drops = 0
    while covered[e] < f:
        drops += 1
        for j in range(e, 0, -1):  # downwards: covered[j-1] is still last round's value
            covered[j] = covered[j - 1] + covered[j] + 1
    return drops


# Minimal interview version
def minimal(e, f):
    dp, m = [0] * (e + 1), 0
    while dp[e] < f:
        m += 1
        for j in range(e, 0, -1):
            dp[j] += dp[j - 1] + 1
    return m


def main() -> None:
    for e, f in ((1, 2), (2, 6), (3, 14), (2, 100), (1, 50), (5, 0), (100, 10_000), (2, 10**6), (64, 10**18)):
        print(f"{e:3} eggs, {f:>20} floors -> {solve(e, f)} drops")
    print(f"brute force agrees f<=10: {all(brute_force(e, f) == solve(e, f) for e in (1, 2, 3) for f in range(11))}")
    print(f"memoised/tabulated agree f<=60: "
          f"{all(memoised(e, f) == tabulated(e, f) == solve(e, f) for e in (1, 2, 3, 4) for f in (0, 1, 7, 33, 60))}")
    print(f"minimal agrees: {all(minimal(e, f) == solve(e, f) for e in range(1, 6) for f in range(200))}")


if __name__ == "__main__":
    main()
