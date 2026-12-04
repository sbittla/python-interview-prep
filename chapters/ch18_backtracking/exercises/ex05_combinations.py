"""
Exercise 05 — Combinations (n choose k)            [Tier: ★ Core]
Chapter 18 · Pattern: backtracking with bound pruning · Target time: 10 min

Problem
-------
Return every way to choose k distinct numbers from 1..n, each as an increasing list, in
lexicographic order.

Examples
--------
>>> solve(4, 2)
[[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]

Constraints
-----------
- 1 <= n <= 20, 0 <= k <= n

Hints
-----
- Same start-index template as subsets, but only record paths of length k.
- Prune: if the numbers left cannot fill the k - len(path) open slots, stop the loop early.

Your task
---------
Implement `brute_force` (filter all subsets by size), `solve` with `prune` on/off and a
`stats['calls']` counter.

Follow-ups
----------
- Return them lazily, or return only the m-th combination.
- Combination sum (Exercise 06) replaces the fixed size with a target sum.
"""
from __future__ import annotations


def brute_force(n: int, k: int) -> list[list[int]]:
    raise NotImplementedError("TODO")


def solve(n: int, k: int, prune: bool = True, stats: dict | None = None) -> list[list[int]]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("solve(4, 2)        =", solve(4, 2))
    print("matches brute force:", solve(4, 2) == brute_force(4, 2))
    print("solve(3, 3)        =", solve(3, 3))
    print("solve(3, 0)        =", solve(3, 0))
    for n, k in [(10, 5), (15, 12), (20, 18)]:
        a: dict = {}
        b: dict = {}
        solve(n, k, prune=False, stats=a)
        res = solve(n, k, prune=True, stats=b)
        print(f"n={n:2d} k={k:2d}: {len(res):5d} combos, calls without pruning={a['calls']:7d}, "
              f"with pruning={b['calls']:5d}")


if __name__ == "__main__":
    main()
