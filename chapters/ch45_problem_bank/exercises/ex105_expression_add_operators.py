"""
Exercise 105 — Insert Operators to Hit a Target               [Tier: ◆ Extended]
Chapter 45 · Recursion and backtracking · Advanced · Pattern: Backtracking with running value and last operand · Target time: 40 min

Problem
-------
Given a string of digits and an integer target, insert the binary operators +, - or *
between some of the digits (or nothing, which joins digits into a longer number) so that
the expression evaluates to target under normal precedence (* before + and -). Return
every such expression, sorted. Numbers may not have leading zeros ("05" is not allowed,
"0" is). (Resembles the well-known "Expression Add Operators" problem.)

Examples
--------
>>> solve("123", 6)
['1*2*3', '1+2+3']
>>> solve("232", 8)
['2*3+2', '2+3*2']
>>> solve("105", 5)
['1*0+5', '10-5']

Constraints
-----------
- 1 <= len(num) <= 10; target fits in a 32-bit signed int.

Hidden edge cases
-----------------
- "00" with target 0: '0+0', '0-0', '0*0' are valid; "00" itself is not.
- Multiplication after addition must "undo" the last addend: 1+2*3 is 7, not 9.
- A long number such as "2147483648" may itself exceed the 32-bit range; Python ints are fine.
- A one-digit string returns [num] only if it equals target.

Hints
-----
1. At each step, choose the next operand (one or more digits) and the operator before it.
2. Track the running value and the last operand. For '*', replace the last operand:
   value - last + last * operand.
3. Stop extending an operand once it starts with '0' and has one digit.

Follow-ups
----------
- Add division (truncate toward zero or exact rationals?) — the last-operand trick still works.
- Return only the count of expressions.
- Allow parentheses: then it becomes the interval problem of exercise 102.

Common wrong answers
--------------------
- Evaluating left to right without precedence.
- Allowing operands like "05".
- Using eval() on generated strings (slow, and "05" is a SyntaxError in Python 3).
"""
from __future__ import annotations

from itertools import product


def _evaluate(expr: str) -> int:
    """Evaluate digits with + - * using precedence (no eval)."""
    total, term, sign, num = 0, 1, 1, ""
    pending_mul = False
    for ch in expr + "+":
        if ch.isdigit():
            num += ch
            continue
        value = int(num)
        num = ""
        term = term * value if pending_mul else value
        if ch == "*":
            pending_mul = True
            continue
        total += sign * term
        sign = 1 if ch == "+" else -1
        pending_mul = False
    return total


def brute_force(num: str, target: int) -> list[str]:
    """Fill every gap with '', '+', '-' or '*' and evaluate."""
    raise NotImplementedError("TODO")


def solve(num: str, target: int) -> list[str]:
    """Backtracking with (value so far, last operand)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(num, target):
    raise NotImplementedError("TODO")


def main() -> None:
    for num, target in (("123", 6), ("232", 8), ("105", 5), ("00", 0), ("3456237490", 9191), ("7", 7), ("7", 3)):
        print(f"{num!r:13} target {target:5} -> {solve(num, target)}")
    print(f"'123456789' = 100 has {len(solve('123456789', 100))} expressions; first: {solve('123456789', 100)[0]}")
    print(f"evaluator: 1+2*3-4*5*2+10 = {_evaluate('1+2*3-4*5*2+10')}")
    print(f"brute force agrees: {brute_force('1234', 10) == solve('1234', 10)}")
    print(f"minimal agrees: {minimal('2147483648', -2147483648) == solve('2147483648', -2147483648)}")


if __name__ == "__main__":
    main()
