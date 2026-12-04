"""
Exercise 10 — Statistics From an Exhausted Iterator     [Tier: ★ Core]
Chapter 07 · Pattern: find-and-fix (iteration) · Target time: 8 min

Problem
-------
`summary(values)` receives ANY iterable of numbers — a list, a generator
expression, a `map` object — and must return `(minimum, maximum, mean)`. The
buggy version calls `min(values)`, then `max(values)`, then `sum(values)`. With a
generator or `map`, the first call consumes everything, so `max` sees an empty
iterator and raises `ValueError`.

Examples
--------
>>> summary([3, 1, 2])
(1, 3, 2.0)
>>> summary(x * x for x in range(4))
(0, 9, 3.5)

Constraints
-----------
- At least one value (an empty input should raise ValueError with a clear message).

Hints
-----
- `min(gen)` consumes the generator: what does `max(gen)` see next?
- Track min, max, total and count in ONE loop; decide what an empty input should do.

Follow-ups
----------
- Which built-ins return single-use iterators? (`zip`, `map`, `filter`,
  `reversed`, `enumerate`, `iter`, generator expressions, file objects.)
- How do you peek at an iterator without losing the item? (`itertools.tee`, or
  re-chain: `itertools.chain([first], it)`.)
"""
from __future__ import annotations

from typing import Iterable


def buggy_summary(values: Iterable[float]) -> tuple[float, float, float]:
    lo = min(values)
    hi = max(values)          # ValueError if `values` was a one-shot iterator
    mean = sum(values) / len(list(values))
    return lo, hi, mean


def summary(values: Iterable[float]) -> tuple[float, float, float]:
    """Single pass over any iterable: O(n) time, O(1) extra space."""
    raise NotImplementedError("TODO")


def main() -> None:
    print("buggy on a list:", buggy_summary([3, 1, 2]))
    try:
        buggy_summary(x * x for x in range(4))
    except ValueError as exc:
        print("buggy on a generator:", type(exc).__name__, "-", exc)
    print("fixed on a list:", summary([3, 1, 2]))
    print("fixed on a generator:", summary(x * x for x in range(4)))
    print("fixed on map:", summary(map(int, ["5", "7"])))
    z = zip("ab", [1, 2])
    print("zip first pass:", list(z), "| second pass:", list(z))


if __name__ == "__main__":
    main()
