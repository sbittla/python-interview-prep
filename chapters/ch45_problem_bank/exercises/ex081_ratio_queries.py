"""
Exercise 081 — Ratio Queries Between Currencies            [Tier: ★ Core]
Chapter 45 · Graphs · Intermediate · Pattern: Weighted graph / weighted union-find · Target time: 25 min

Problem
-------
You are given exchange facts `(a, b, rate)`, each meaning "one unit of `a` is worth
`rate` units of `b`" (so a / b == rate). Rates are positive and consistent. For each
query `(x, y)` return how many units of `y` one unit of `x` is worth, or -1.0 if it
cannot be derived from the facts. (Resembles the well-known "Evaluate Division"
problem.)

Examples
--------
>>> solve([("usd", "eur", 0.5), ("eur", "gbp", 0.8)], [("usd", "gbp"), ("gbp", "usd"), ("usd", "jpy")])
[0.4, 2.5, -1.0]
>>> solve([("a", "b", 2.0)], [("a", "a"), ("z", "z")])
[1.0, -1.0]

Constraints
-----------
- 1 <= number of facts, queries <= 10^4
- 0 < rate <= 10^6; facts never contradict each other.
- Names are non-empty strings.

Hidden edge cases
-----------------
- Query (x, x) for a known x is 1.0; for an unknown x it is -1.0.
- Two names that both appear in facts but in different components: -1.0.
- Long chains (10^4 facts in a line) make a recursive DFS or recursive find
  overflow the call stack.

Hints
-----
1. Build a graph: edge a -> b with weight rate, and b -> a with weight 1 / rate.
2. The answer to (x, y) is the product of weights along any path x -> y.
3. To answer many queries fast, store for each name its value relative to a group
   root; then x / y == value[x] / value[y] when they share a root.

Follow-ups
----------
- Detect contradictory facts (a union where both are already joined with a
  different ratio).
- Arbitrage: find a cycle whose rate product exceeds 1 (Bellman-Ford on -log rate).
- Facts arrive online interleaved with queries: union-find handles this directly.

Common wrong answers
--------------------
- Adding only the forward edge, so reverse queries fail.
- Returning 1.0 for (x, x) when x was never seen.
- Forgetting to multiply ratios during path compression, corrupting later answers.
"""
from __future__ import annotations

from collections import defaultdict, deque


def bfs_per_query(facts: list[tuple[str, str, float]], queries: list[tuple[str, str]]) -> list[float]:
    """Build the weighted graph and BFS once per query."""
    raise NotImplementedError("TODO")


def solve(facts: list[tuple[str, str, float]], queries: list[tuple[str, str]]) -> list[float]:
    """Weighted union-find; value(x) / value(root) is stored as ratio[x]."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(facts, queries):
    raise NotImplementedError("TODO")


def main() -> None:
    facts = [("usd", "eur", 0.5), ("eur", "gbp", 0.8), ("cad", "aud", 1.1)]
    queries = [("usd", "gbp"), ("gbp", "usd"), ("usd", "jpy"), ("usd", "usd"),
               ("jpy", "jpy"), ("usd", "cad"), ("aud", "cad")]
    for q, ans in zip(queries, solve(facts, queries)):
        print(f"{q[0]} -> {q[1]}: {round(ans, 6)}")
    chain = [(f"c{i}", f"c{i + 1}", 2.0 if i % 2 else 0.5) for i in range(10_000)]
    print(f"10000-link chain c0 -> c10000: {round(solve(chain, [('c0', 'c10000')])[0], 6)}")
    agree = all(abs(p - q) < 1e-9 for p, q in zip(solve(facts, queries), bfs_per_query(facts, queries)))
    print(f"bfs per query agrees: {agree}")
    print(f"minimal: {[round(v, 6) for v in minimal(facts, queries[:3])]}")


if __name__ == "__main__":
    main()
