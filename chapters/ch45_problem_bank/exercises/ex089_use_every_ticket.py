"""
Exercise 089 — Use Every Ticket Exactly Once               [Tier: ◆ Extended]
Chapter 45 · Graphs · Advanced · Pattern: Eulerian path (Hierholzer, iterative) · Target time: 35 min

Problem
-------
You hold a pile of one-way plane tickets `(src, dst)` and start at airport `start`.
Plan a trip that uses every ticket exactly once (tickets may repeat; each copy is used
once). At least one such trip is guaranteed to exist. Among all valid trips, return
the airport sequence that is smallest when compared element by element as strings.
(Resembles the well-known "Reconstruct Itinerary" problem, with the start airport
as a parameter.)

Examples
--------
>>> solve([("MUC", "LHR"), ("JFK", "MUC"), ("SFO", "SJC"), ("LHR", "SFO")], "JFK")
['JFK', 'MUC', 'LHR', 'SFO', 'SJC']
>>> solve([("A", "B"), ("A", "C"), ("C", "A")], "A")
['A', 'C', 'A', 'B']
>>> solve([], "X")
['X']

Constraints
-----------
- 0 <= len(tickets) <= 10^5
- Airport codes are non-empty strings; a valid trip always exists.

Hidden edge cases
-----------------
- Greedy "always take the smallest destination" walks into a dead end ("B" in the
  second example) before using all tickets.
- Duplicate tickets must each be used.
- 10^5 tickets in one long chain: a recursive Hierholzer overflows the call stack.

Hints
-----
1. Airports are nodes, tickets are edges; you need an Eulerian path from `start`.
2. Hierholzer: walk greedily (smallest destination first) until stuck; the stuck
   airport is the END of the remaining route. Back up and splice in detours.
3. Keep each adjacency list sorted in reverse so `pop()` gives the smallest.

Follow-ups
----------
- No start given: start at the node with out-degree - in-degree == 1 (or anywhere
  if all balanced).
- Decide whether a valid trip exists at all (degree checks + connectivity).
- Undirected version (domino chains): remove each edge from both endpoints.

Common wrong answers
--------------------
- Pure greedy walk without backtracking or post-order splicing.
- Appending airports in pre-order instead of post-order (when stuck).
- Using a set for destinations and losing duplicate tickets.
- Recursive DFS with RecursionError on long inputs.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import permutations


def brute_force(tickets: list[tuple[str, str]], start: str) -> list[str]:
    """Every ordering of the tickets that chains from start; keep the smallest."""
    raise NotImplementedError("TODO")


def solve(tickets: list[tuple[str, str]], start: str) -> list[str]:
    """Iterative Hierholzer: smallest destination first, record airports when stuck."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(tickets, start):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [
        ([("MUC", "LHR"), ("JFK", "MUC"), ("SFO", "SJC"), ("LHR", "SFO")], "JFK"),
        ([("A", "B"), ("A", "C"), ("C", "A")], "A"),
        ([], "X"),
        ([("A", "B"), ("A", "B"), ("B", "A")], "A"),
        ([("JFK", "SFO"), ("JFK", "ATL"), ("SFO", "ATL"), ("ATL", "JFK"), ("ATL", "SFO")], "JFK"),
    ]
    for tickets, start in cases:
        print(f"from {start} with {tickets} -> {solve(tickets, start)}")
    chain = [(f"P{i:06d}", f"P{i + 1:06d}") for i in range(100_000)]
    trip = solve(chain[::-1], "P000000")
    print(f"100000-ticket chain: {len(trip)} airports, ends at {trip[-1]}")
    print(f"brute force agrees: {all(brute_force(t, s) == solve(t, s) for t, s in cases)}")
    print(f"minimal: {minimal(*cases[1])}")


if __name__ == "__main__":
    main()
