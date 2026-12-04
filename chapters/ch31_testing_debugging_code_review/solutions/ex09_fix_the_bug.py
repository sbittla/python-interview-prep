"""
Exercise 09 — "Fix the Bug" Timed Set (5 bugs, 5 minutes each)   [Tier: ★ Core]
Chapter 31 · Pattern: failing test -> root cause -> minimal fix · Target time: 25 min

Problem
-------
Each ``*_buggy`` function below came with a bug report. For each one: find an input that
fails, name the root cause in one sentence, and write the minimal fixed version (same name
without ``_buggy``). Do not rewrite the whole function; interviewers grade a small, precise diff.

1. ``find_index_buggy(sorted_xs, target)`` — binary search; crashes for some targets.
2. ``add_tag_buggy(tag, tags=[])`` — tags leak between unrelated calls.
3. ``window_sums_buggy(xs, k)`` — sum of each length-k window; one window is missing.
4. ``drop_negatives_buggy(xs)`` — removes negatives in place; some survive.
5. ``is_anagram_buggy(a, b)`` — says "aab" and "abb" are anagrams.

Examples
--------
>>> find_index([1, 3, 5], 6)
-1
>>> window_sums([1, 2, 3, 4], 2)
[3, 5, 7]
>>> drop_negatives([-1, -2, 3])
[3]

Constraints
-----------
- Keep each fix's complexity: binary search O(log n), window sums O(n), anagram O(n).

Approach ladder
---------------
1. Brute force — reread the code line by line until something looks odd. Slow and you may fix
   the wrong line.
2. Improved   — write the failing test first (the report's input), then trace by hand. O(n)
   per trace, but you now know when you are done.
3. Optimal    — failing test + edge-case sweep (empty, one element, boundaries, duplicates) to
   find the smallest failing input, then a one-line fix, then rerun the full table.
   Why move up: the smallest failing input names the root cause for you.

Follow-ups
----------
- For each bug, which test category (§31.2: happy, edge, error, property) would have caught it?
- Bug 2 is §7.1, bug 4 is §7.11: know the gotcha catalogue so you spot them on sight.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


# 1 ------------------------------------------------------------------ binary search
def find_index_buggy(xs: list[int], target: int) -> int:
    lo, hi = 0, len(xs)
    while lo <= hi:                                  # hi == len(xs) is out of range
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def find_index(xs: list[int], target: int) -> int:
    lo, hi = 0, len(xs) - 1                          # FIX: inclusive upper bound
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


# 2 ------------------------------------------------------------------ mutable default
def add_tag_buggy(tag: str, tags: list[str] = []) -> list[str]:  # noqa: B006 - the bug
    tags.append(tag)
    return tags


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    tags = [] if tags is None else tags              # FIX: fresh list per call
    tags.append(tag)
    return tags


# 3 ------------------------------------------------------------------ sliding window
def window_sums_buggy(xs: list[int], k: int) -> list[int]:
    if k <= 0 or k > len(xs):
        return []
    s = sum(xs[:k])
    out = [s]
    for i in range(k, len(xs) - 1):                  # stops one window early
        s += xs[i] - xs[i - k]
        out.append(s)
    return out


def window_sums(xs: list[int], k: int) -> list[int]:
    if k <= 0 or k > len(xs):
        return []
    s = sum(xs[:k])
    out = [s]
    for i in range(k, len(xs)):                      # FIX: last window ends at len(xs) - 1
        s += xs[i] - xs[i - k]
        out.append(s)
    return out


# 4 ------------------------------------------------------------------ mutate while iterating
def drop_negatives_buggy(xs: list[int]) -> list[int]:
    for x in xs:
        if x < 0:
            xs.remove(x)                             # shifts the next item under the iterator
    return xs


def drop_negatives(xs: list[int]) -> list[int]:
    xs[:] = [x for x in xs if x >= 0]                # FIX: rebuild, keep it in place, O(n)
    return xs


# 5 ------------------------------------------------------------------ anagram
def is_anagram_buggy(a: str, b: str) -> bool:
    return set(a) == set(b)                          # sets forget multiplicity


def is_anagram(a: str, b: str) -> bool:
    return Counter(a) == Counter(b)                  # FIX: compare counts


# ------------------------------------------------------------------ the bug table
@dataclass(frozen=True)
class Bug:
    name: str
    buggy: Callable
    fixed: Callable
    cases: tuple[tuple[tuple, Any], ...]             # (args, expected); at least one fails
    root_cause: str


def _fresh(args: tuple) -> tuple:
    return tuple(list(a) if isinstance(a, list) else a for a in args)


BUGS = [
    Bug("find_index", find_index_buggy, find_index,
        ((([1, 3, 5], 6), -1), (([1, 3, 5], 5), 2), (([], 1), -1), (([1, 3, 5], 0), -1)),
        "hi starts at len(xs) but the loop treats it as inclusive: xs[len(xs)] IndexError"),
    Bug("add_tag", add_tag_buggy, add_tag,
        ((("a",), ["a"]), (("b",), ["b"]), (("c", ["x"]), ["x", "c"])),
        "the default list is created once at def time and shared by every call"),
    Bug("window_sums", window_sums_buggy, window_sums,
        ((([1, 2, 3, 4], 2), [3, 5, 7]), (([5], 1), [5]), (([1, 2], 3), []), (([1, 2, 3], 3), [6])),
        "range stops at len(xs) - 1, dropping the last window"),
    Bug("drop_negatives", drop_negatives_buggy, drop_negatives,
        ((([-1, -2, 3],), [3]), (([],), []), (([1, -1],), [1]), (([-5],), [])),
        "list.remove during iteration shifts items, so the iterator skips one"),
    Bug("is_anagram", is_anagram_buggy, is_anagram,
        ((("aab", "abb"), False), (("listen", "silent"), True), (("", ""), True), (("a", "aa"), False)),
        "set() drops multiplicity; compare Counter objects"),
]


def first_failure(fn: Callable, cases) -> tuple | None:
    """Return (args, expected, got-or-exception) for the first failing case, else None."""
    for args, expected in cases:
        try:
            got = fn(*_fresh(args))
        except Exception as exc:  # noqa: BLE001 - a crash is a failure
            return args, expected, f"{type(exc).__name__}: {exc}"
        if got != expected:
            return args, expected, got
    return None


def solve(name: str) -> bool:
    """True when the fixed version of bug ``name`` passes all its cases."""
    bug = next(b for b in BUGS if b.name == name)
    return first_failure(bug.fixed, bug.cases) is None


def main() -> None:
    for bug in BUGS:
        args, expected, got = first_failure(bug.buggy, bug.cases)
        shown = ", ".join(map(repr, args))
        print(f"{bug.name}({shown}): expected {expected!r}, buggy gave {got!r}")
        print(f"   cause: {bug.root_cause}")
        print(f"   fixed passes all {len(bug.cases)} cases: {first_failure(bug.fixed, bug.cases) is None}")
    print("add_tag_buggy returns the same list every call:", add_tag_buggy("z") is add_tag_buggy("z"))


if __name__ == "__main__":
    main()
