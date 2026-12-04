"""
Exercise 135 — Average Travel Time Between Transit Stations  [Tier: ★ Core]
Chapter 45 · Design-style problems · Intermediate · Pattern: Two hash maps (open trips, route aggregates) · Target time: 15 min

Problem
-------
A metro system logs card taps. Design `TransitTimes()`:
- `check_in(card, station, t)`: card enters at station at time t.
- `check_out(card, station, t)`: card leaves at station at time t (always after a
  matching check_in).
- `average(start, end)`: mean travel time of all completed trips from start to end
  (direction matters), rounded to 5 decimals; return -1.0 if there are none.
`solve(ops, args)` replays an operation list (ops[0] is the constructor) and returns each
call's result (None for the constructor, check_in and check_out). (A twist on the
well-known "Design Underground System" problem: unseen routes must not crash.)

Examples
--------
>>> solve(["TransitTimes", "check_in", "check_out", "check_in", "check_out", "average", "average"],
...       [[], [1, "A", 3], [1, "B", 8], [2, "A", 10], [2, "B", 22], ["A", "B"], ["B", "A"]])
[None, None, None, None, None, 8.5, -1.0]

Constraints
-----------
- Up to 2 * 10^4 calls; card ids are ints; station names are strings; 0 <= t <= 10^6.
- A card is checked in at most once at a time.

Hidden edge cases
-----------------
- A -> B and B -> A are different routes.
- The same card can make many trips; its open trip is replaced after each check_out.
- A trip that starts and ends at the same station is a valid route (A -> A).
- average for a route never travelled: -1.0, not ZeroDivisionError.

Hints
-----
1. While a card is travelling you only need (start station, start time).
2. For averages you never need individual trips: keep (total time, count) per route.

Approach ladder
---------------
1. Brute force — store every completed trip in a list; average scans the list.
   O(1) check-in/out, O(trips) average.
2. Optimal — open[card] = (station, t); on check_out, pop it and add the duration to
   totals[(start, end)] = [sum, count]. O(1) for every call, O(cards + routes) space.
   We move up because averages are queried far more often than they change.

Complexity
----------
Optimal: O(1) per call; O(open cards + distinct routes) space.

Follow-ups
----------
- Median or p95 travel time per route (keep a sorted list or a t-digest per route).
- Averages over the last hour only (sliding window per route).
- Unmatched check_out (lost tap): define and test the behaviour (ignore + log).

Common wrong answers
--------------------
- Keying routes by the unordered pair, merging both directions.
- Keeping the card's entry after check_out, so a later trip reuses the old start.
- Integer division for the mean.
"""
from __future__ import annotations


def _replay(cls, ops: list[str], args: list[list]) -> list:
    """Construct with args[0], then call each later op; collect the return values."""
    obj = cls(*args[0])
    out: list = [None]
    for op, a in zip(ops[1:], args[1:]):
        out.append(getattr(obj, op)(*a))
    return out


class TripLogTransit:
    """Brute force: remember every finished trip, scan on each query."""

    def __init__(self) -> None:
        self.open: dict[int, tuple[str, int]] = {}
        self.trips: list[tuple[str, str, int]] = []

    def check_in(self, card: int, station: str, t: int) -> None:
        self.open[card] = (station, t)

    def check_out(self, card: int, station: str, t: int) -> None:
        start, t0 = self.open.pop(card)
        self.trips.append((start, station, t - t0))

    def average(self, start: str, end: str) -> float:
        times = [d for s, e, d in self.trips if s == start and e == end]
        return round(sum(times) / len(times), 5) if times else -1.0


class TransitTimes:
    """open trips by card, plus running (sum, count) per directed route."""

    def __init__(self) -> None:
        self.open: dict[int, tuple[str, int]] = {}
        self.totals: dict[tuple[str, str], list[int]] = {}

    def check_in(self, card: int, station: str, t: int) -> None:
        self.open[card] = (station, t)

    def check_out(self, card: int, station: str, t: int) -> None:
        start, t0 = self.open.pop(card)
        agg = self.totals.setdefault((start, station), [0, 0])
        agg[0] += t - t0
        agg[1] += 1

    def average(self, start: str, end: str) -> float:
        agg = self.totals.get((start, end))
        return round(agg[0] / agg[1], 5) if agg else -1.0


def brute_force(ops: list[str], args: list[list]) -> list:
    return _replay(TripLogTransit, ops, args)


def solve(ops: list[str], args: list[list]) -> list:
    return _replay(TransitTimes, ops, args)


# Minimal interview version
def minimal(ops, args):
    from collections import defaultdict

    class Transit:
        def __init__(self):
            self.ins, self.agg = {}, defaultdict(lambda: [0, 0])

        def check_in(self, c, s, t):
            self.ins[c] = (s, t)

        def check_out(self, c, s, t):
            s0, t0 = self.ins.pop(c)
            a = self.agg[s0, s]
            a[0] += t - t0
            a[1] += 1

        def average(self, a, b):
            tot, n = self.agg.get((a, b), (0, 0))
            return round(tot / n, 5) if n else -1.0

    return _replay(Transit, ops, args)


def main() -> None:
    ops = ["TransitTimes", "check_in", "check_out", "check_in", "check_out", "average", "average"]
    args = [[], [1, "A", 3], [1, "B", 8], [2, "A", 10], [2, "B", 22], ["A", "B"], ["B", "A"]]
    print(f"example -> {solve(ops, args)}")
    ops2 = ["TransitTimes", "check_in", "check_in", "check_out", "check_out", "check_in",
            "check_out", "average", "average", "average"]
    args2 = [[], [7, "Leyton", 3], [9, "Paradise", 8], [7, "Waterloo", 15], [9, "Leyton", 10],
             [7, "Leyton", 20], [7, "Waterloo", 30], ["Leyton", "Waterloo"], ["Paradise", "Leyton"],
             ["Waterloo", "Leyton"]]
    print(f"same card twice -> {solve(ops2, args2)}")
    print(f"trip-log version agrees: {brute_force(ops2, args2) == solve(ops2, args2)}")
    print(f"minimal version: {minimal(ops2, args2)}")


if __name__ == "__main__":
    main()
