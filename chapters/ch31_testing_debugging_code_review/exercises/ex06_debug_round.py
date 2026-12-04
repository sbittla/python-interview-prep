"""
Exercise 06 — A Debugging Round: Reproduce, Isolate, Fix, Verify   [Tier: ★ Core]
Chapter 31 · Pattern: oracle check + delta debugging + regression test · Target time: 30 min

Problem
-------
A teammate's ``merge_intervals_buggy`` merges closed integer intervals, but a production report
says some bookings vanish. You get the 12-interval input from the report and nothing else.

Work the four steps of a debugging round:

1. Reproduce — ``reproduce(fn, case)`` compares ``fn(case)`` with a slow but obviously correct
   oracle ``merge_oracle`` and returns ``(ok, got, expected)``.
2. Isolate — ``ddmin(case, fails)`` shrinks the failing input to a 1-minimal failing subset
   (removing any single remaining interval makes the failure go away).
3. Fix — ``merge_intervals`` (the corrected function).
4. Verify — the minimal case becomes a regression test; ``agrees_with_oracle(fn, seed, trials)``
   then compares the fix with the oracle on seeded random inputs.

Examples
--------
>>> merge_intervals_buggy([(1, 10), (2, 3)])
[(1, 3)]
>>> merge_intervals([(1, 10), (2, 3)])
[(1, 10)]
>>> merge_intervals([(5, 6), (1, 2), (2, 4)])
[(1, 4), (5, 6)]

Constraints
-----------
- Intervals are ``(start, end)`` with ``start <= end``; touching intervals such as (1, 2) and
  (2, 4) merge. Up to 10^5 intervals.

Hints
-----
- Oracle: repeatedly merge any overlapping pair until nothing changes; slow is fine.
- ddmin: split into n chunks; if removing one chunk still fails, keep the rest and use
  n - 1 chunks (at least 2); otherwise double n; stop when n exceeds the length.
- Compare the buggy and fixed versions on the minimal case: what does the contained interval do?

Follow-ups
----------
- What if the bug only shows on large inputs (performance)? Isolate with a profiler, not ddmin.
- Write the regression test *before* the fix and watch it fail: proves the test can catch it.
- Half-open intervals [s, e): touching intervals should then NOT merge. Ask which one is meant.
"""
from __future__ import annotations

import random
from collections.abc import Callable, Sequence

Interval = tuple[int, int]

REPORTED_CASE: list[Interval] = [
    (40, 45), (3, 5), (12, 30), (50, 52), (1, 2), (14, 16),
    (60, 61), (20, 22), (8, 9), (33, 34), (70, 75), (71, 72),
]


def merge_intervals_buggy(intervals: Sequence[Interval]) -> list[Interval]:
    """The code under investigation."""
    merged: list[list[int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = end                      # BUG: should keep the larger end
        else:
            merged.append([start, end])
    return [tuple(m) for m in merged]


def merge_oracle(intervals: Sequence[Interval]) -> list[Interval]:
    """Slow but obviously correct: merge any overlapping pair until nothing changes. O(n^3)."""
    raise NotImplementedError("TODO")


def reproduce(fn: Callable, case: Sequence[Interval]) -> tuple[bool, list, list]:
    raise NotImplementedError("TODO")


def ddmin(case: Sequence, fails: Callable[[list], bool]) -> list:
    """Zeller's delta debugging (complement-removal form). Requires fails(case) to be True."""
    raise NotImplementedError("TODO")


def merge_intervals(intervals: Sequence[Interval]) -> list[Interval]:
    raise NotImplementedError("TODO")


def solve(intervals: Sequence[Interval]) -> list[Interval]:
    return merge_intervals(intervals)


def random_intervals(rng: random.Random, n_max: int = 8, span: int = 30) -> list[Interval]:
    out = []
    for _ in range(rng.randint(0, n_max)):
        s = rng.randint(0, span)
        out.append((s, s + rng.randint(0, 10)))
    return out


def agrees_with_oracle(fn: Callable, seed: int, trials: int = 300) -> list[Interval] | None:
    """Return the first random input where fn disagrees with the oracle, else None."""
    raise NotImplementedError("TODO")


def main() -> None:
    print("1. Reproduce")
    ok, got, expected = reproduce(merge_intervals_buggy, REPORTED_CASE)
    print(f"   ok={ok}\n   got      {got}\n   expected {expected}")

    print("2. Isolate (ddmin)")
    calls = 0

    def fails(case: list) -> bool:
        nonlocal calls
        calls += 1
        return not reproduce(merge_intervals_buggy, case)[0]

    minimal = ddmin(REPORTED_CASE, fails)
    print(f"   {len(REPORTED_CASE)} intervals -> {minimal} after {calls} test runs")
    print(f"   buggy {merge_intervals_buggy(minimal)} vs oracle {merge_oracle(minimal)}")

    print("3. Fix: keep max(previous end, end)")
    print(f"   fixed on minimal case: {merge_intervals(minimal)}")

    print("4. Verify")
    print(f"   regression case passes: {merge_intervals(minimal) == merge_oracle(minimal)}")
    print(f"   reported case passes:   {reproduce(merge_intervals, REPORTED_CASE)[0]}")
    print(f"   random check, buggy, seed 0: counterexample {agrees_with_oracle(merge_intervals_buggy, 0)}")
    print(f"   random check, fixed, seeds 0-4: "
          f"{[agrees_with_oracle(merge_intervals, s) for s in range(5)]}")


if __name__ == "__main__":
    main()
