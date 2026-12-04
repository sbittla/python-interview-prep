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

Approach ladder
---------------
1. Brute force — stare at the code / print everything on the 12-interval input. Slow, and you
   may "fix" a symptom. Reading costs O(n) per print, but the human cost dominates.
2. Improved   — manual bisection: delete half the input, keep the half that still fails.
   O(log n) rounds when one half fails; stalls when the failure needs items from both halves.
3. Optimal    — delta debugging (ddmin): try removing chunks of size n/2, n/4, ... and keep any
   removal that still fails. Worst case O(n^2) test runs, usually far fewer; the result is
   1-minimal, so the root cause is visible (here two intervals, one containing the other).
   Why move up: rung 2 can get stuck; ddmin always ends at a minimal failing case.
   The fix itself is O(n log n) for the sort plus O(n) to sweep.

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
    items = [tuple(iv) for iv in intervals]
    changed = True
    while changed:
        changed = False
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (a, b), (c, d) = items[i], items[j]
                if a <= d and c <= b:                # closed intervals overlap or touch
                    items[i] = (min(a, c), max(b, d))
                    del items[j]
                    changed = True
                    break
            if changed:
                break
    return sorted(items)


def reproduce(fn: Callable, case: Sequence[Interval]) -> tuple[bool, list, list]:
    got, expected = fn(case), merge_oracle(case)
    return got == expected, got, expected


def ddmin(case: Sequence, fails: Callable[[list], bool]) -> list:
    """Zeller's delta debugging (complement-removal form). Requires fails(case) to be True."""
    items = list(case)
    if not fails(items):
        raise ValueError("ddmin needs a failing input")
    n = 2
    while len(items) >= 2:
        size = len(items) // n
        removed = False
        for start in range(0, len(items), size):
            complement = items[:start] + items[start + size:]
            if complement and fails(complement):
                items, n, removed = complement, max(n - 1, 2), True
                break
        if not removed:
            if n >= len(items):
                break
            n = min(2 * n, len(items))
    return items


def merge_intervals(intervals: Sequence[Interval]) -> list[Interval]:
    merged: list[list[int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)  # FIX: a contained interval must not shrink
        else:
            merged.append([start, end])
    return [tuple(m) for m in merged]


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
    rng = random.Random(seed)
    for _ in range(trials):
        case = random_intervals(rng)
        if fn(case) != merge_oracle(case):
            return case
    return None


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
