"""
Exercise 102 — Every Value an Expression Can Take            [Tier: ◆ Extended]
Chapter 45 · Recursion and backtracking · Intermediate · Pattern: Divide and conquer on the last operator + memo · Target time: 25 min

Problem
-------
You are given an arithmetic expression made of non-negative integers and the binary
operators +, - and *, with no spaces and no brackets. Brackets may be inserted in any
way that fully groups the expression. Return the value of every distinct grouping, as a
sorted list (a value appears once per grouping that produces it, so duplicates are
kept). (Resembles the well-known "Different Ways to Add Parentheses" problem.)

Examples
--------
>>> solve("2-1-1")
[0, 2]
>>> solve("2*3-4*5")
[-34, -14, -10, -10, 10]
>>> solve("42")
[42]

Constraints
-----------
- 1 <= len(expression) <= 20; numbers are 0-99; operators are +, -, *.
- The number of groupings with m operators is the Catalan number C(m).

Hidden edge cases
-----------------
- A single number has exactly one grouping (itself).
- Multi-digit numbers must be parsed as one token ("10+5" has one operator).
- Duplicate values from different groupings must all be returned.

Hints
-----
1. Pick the operator that is applied last; it splits the tokens into a left and right part.
2. Every value of the left part combines with every value of the right part.
3. The same token range is solved many times: cache it by (i, j).

Follow-ups
----------
- Return only the distinct values (use sets per range).
- Return the maximum value only: keep (min, max) per range — a classic interval DP.
- Add division with exact rational results (fractions.Fraction) and skip division by zero.

Common wrong answers
--------------------
- Splitting the string by characters and treating "12" as two numbers.
- Deduplicating results, which changes the answer.
- Forgetting the base case for a range with no operator.
"""
from __future__ import annotations

import operator
import re
from functools import lru_cache

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def tokenize(expression: str) -> tuple[list[int], list[str]]:
    parts = re.findall(r"\d+|[+\-*]", expression)
    return [int(p) for p in parts[0::2]], parts[1::2]


def brute_force(expression: str) -> list[int]:
    """Plain recursion over the last operator, no caching."""
    raise NotImplementedError("TODO")


def solve(expression: str) -> list[int]:
    """Recursion on the last operator, memoised per token range."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(expression):
    raise NotImplementedError("TODO")


def main() -> None:
    for e in ("2-1-1", "2*3-4*5", "42", "10+5", "1+2+3+4"):
        print(f"{e:10} -> {solve(e)}")
    long_e = "1-2*3+4-5*6+7-8*9"
    print(f"{long_e}: {len(solve(long_e))} groupings (Catalan(8) = 1430), max = {max(solve(long_e))}")
    print(f"brute force agrees: {brute_force('3*4-5+6*2') == solve('3*4-5+6*2')}")
    print(f"minimal agrees: {minimal(long_e) == solve(long_e)}")


if __name__ == "__main__":
    main()
