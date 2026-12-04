"""
Exercise 16 — A Leaderboard That Crashes on None        [Tier: ◆ Extended]
Chapter 07 · Pattern: find-and-fix (sorting) · Target time: 8 min

Problem
-------
`leaderboard(records)` takes dicts like `{"name": "ana", "score": 90}` where
`score` may be `None` (did not finish). Return the names ordered by score
DESCENDING, ties by name ASCENDING, and all `None` scores LAST (themselves in
name order). The buggy version sorts by `r["score"]` with `reverse=True`:
comparing `None` with an int raises TypeError — and even without `None`, tied
scores keep their input order (a reverse sort is still stable) instead of being
sorted by name.

Examples
--------
>>> leaderboard([{"name": "cy", "score": None}, {"name": "bo", "score": 90},
...              {"name": "al", "score": 90}, {"name": "di", "score": 75}])
['al', 'bo', 'di', 'cy']

Constraints
-----------
- Scores are ints or None; names are unique strings.

Hints
-----
- A tuple key compares field by field, and `False < True`.
- Negate numbers for descending order; for the two-pass version sort by the secondary key first.
- A comparator returns negative, zero or positive; wrap it with `functools.cmp_to_key`.

Follow-ups
----------
- Descending by a STRING field and ascending by another? (Negation fails for
  strings: use two stable sorts or cmp_to_key.)
- Is `sorted` stable? (Yes — equal keys keep their input order.)
"""
from __future__ import annotations

from functools import cmp_to_key
from typing import Any

Record = dict[str, Any]


def buggy_leaderboard(records: list[Record]) -> list[str]:
    return [r["name"] for r in sorted(records, key=lambda r: r["score"], reverse=True)]


def leaderboard(records: list[Record]) -> list[str]:
    """Score desc, name asc, None scores last."""
    raise NotImplementedError("TODO")


def leaderboard_two_pass(records: list[Record]) -> list[str]:
    """Same ordering via two STABLE sorts (secondary key first)."""
    raise NotImplementedError("TODO")


def leaderboard_cmp(records: list[Record]) -> list[str]:
    """Same ordering with an old-style comparator (cmp_to_key)."""
    raise NotImplementedError("TODO")


def main() -> None:
    records = [
        {"name": "cy", "score": None},
        {"name": "bo", "score": 90},
        {"name": "al", "score": 90},
        {"name": "di", "score": 75},
        {"name": "ab", "score": None},
    ]
    try:
        buggy_leaderboard(records)
    except TypeError as exc:
        print("buggy:", type(exc).__name__, "-", exc)
    print("fixed (tuple key):", leaderboard(records))
    print("fixed (two stable sorts):", leaderboard_two_pass(records))
    print("fixed (cmp_to_key):", leaderboard_cmp(records))
    print("no None, buggy order:", buggy_leaderboard([r for r in records if r["score"] is not None]))


if __name__ == "__main__":
    main()
