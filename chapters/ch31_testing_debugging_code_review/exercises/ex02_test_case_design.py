"""
Exercise 02 — Designing Test Cases that Catch Real Bugs   [Tier: ★ Core]
Chapter 31 · Pattern: happy / edge / error cases + mutation check · Target time: 25 min

Problem
-------
``chunk(items, size)`` splits a sequence into consecutive lists of length ``size``; the last
list may be shorter. ``size`` must be an int >= 1 (``ValueError`` otherwise; ``TypeError`` for a
non-int such as 2.0 or True). The input must not be modified.

Implement ``chunk`` and design three tables of test cases — HAPPY, EDGE and ERROR. Then
prove the tables are good: run them against five deliberately broken "mutants" of ``chunk``
and report which category kills each mutant. A suite that only kills mutants with HAPPY cases
is too weak.

Examples
--------
>>> chunk([1, 2, 3, 4, 5], 2)
[[1, 2], [3, 4], [5]]
>>> chunk([], 3)
[]

Constraints
-----------
- ``items`` is any sequence (list, tuple, str, range).

Hints
-----
- Boundary values: empty input, size 1, size == len, size > len, uneven split.
- Error cases: size 0 and negative (ValueError), 2.0 and True (TypeError: bool is an int!).
- A mutant is "killed" when at least one case in a category disagrees with the spec.
- Also check the input list is unchanged after the call.

Follow-ups
----------
- What does a surviving mutant tell you? (A missing test, or an equivalent mutant.)
- Real tools: mutmut / cosmic-ray automate this; here we do it by hand with the stdlib.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

import pytest


def chunk(items: Sequence[Any], size: int) -> list[list[Any]]:
    raise NotImplementedError("TODO")


def solve(items: Sequence[Any], size: int) -> list[list[Any]]:
    return chunk(items, size)


# ------------------------------------------------------------------ test-case tables
# (case id, items, size, expected result OR expected exception type)
HAPPY = []  # TODO: fill in
EDGE = []  # TODO: fill in
ERROR = []  # TODO: fill in
CATEGORIES = {"happy": HAPPY, "edge": EDGE, "error": ERROR}


def case_passes(impl: Callable, items: Any, size: Any, expected: Any) -> bool:
    """Run one table row against ``impl``; True if the implementation behaves as specified."""
    raise NotImplementedError("TODO")


# ------------------------------------------------------------------ mutants (planted bugs)
def mutant_drop_last_chunk(items, size):  # off-by-one in range()
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError
    if size < 1:
        raise ValueError
    return [list(items[i:i + size]) for i in range(0, len(items) - size, size)]


def mutant_no_validation(items, size):  # forgot the guards
    # size=0 still raises ValueError -- but only by accident, from range(); size=-1 returns [].
    return [list(items[i:i + size]) for i in range(0, len(items), size)]


def mutant_drop_partial(items, size):  # silently loses the remainder
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError
    if size < 1:
        raise ValueError
    full = len(items) - len(items) % size
    return [list(items[i:i + size]) for i in range(0, full, size)]


def mutant_short_input_shortcut(items, size):  # "optimisation" that breaks empty input
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError
    if size < 1:
        raise ValueError
    if len(items) <= size:
        return [list(items)]
    return [list(items[i:i + size]) for i in range(0, len(items), size)]


def mutant_accepts_floats(items, size):  # int(size) hides a type error
    size = int(size)
    if size < 1:
        raise ValueError
    return [list(items[i:i + size]) for i in range(0, len(items), size)]


MUTANTS = {
    "drop_last_chunk": mutant_drop_last_chunk,
    "no_validation": mutant_no_validation,
    "drop_partial": mutant_drop_partial,
    "short_input_shortcut": mutant_short_input_shortcut,
    "accepts_floats": mutant_accepts_floats,
}


def mutation_report() -> dict[str, list[str]]:
    """For each mutant, the categories whose cases detect (kill) it."""
    raise NotImplementedError("TODO")


# ------------------------------------------------------------------ embedded pytest suite
# TODO: write your pytest tests in this section (see the Problem); run them with
# python -m pytest exercises/<this file>  or  python exercises/<this file>


def _params(table):
    return [pytest.param(items, size, exp, id=case_id) for case_id, items, size, exp in table]


def main() -> None:
    print("chunk([1, 2, 3, 4, 5], 2) =", chunk([1, 2, 3, 4, 5], 2))
    print("chunk('abcdefg', 3)      =", chunk("abcdefg", 3))
    print("chunk([], 3)             =", chunk([], 3))
    print()
    print("Mutation check (which test category kills each planted bug):")
    for name, killers in mutation_report().items():
        status = "killed by " + ", ".join(killers) if killers else "SURVIVED"
        print(f"  {name:<22} {status}")
    happy_only = sum("happy" in k for k in mutation_report().values())
    print(f"  a happy-path-only suite would kill {happy_only}/{len(MUTANTS)} mutants")
    print()
    from ch31_testkit import print_results, run_embedded_tests

    print_results(run_embedded_tests(__file__))


if __name__ == "__main__":
    main()
