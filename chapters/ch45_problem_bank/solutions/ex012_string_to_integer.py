"""
Exercise 012 — Parse a Clamped 32-bit Integer               [Tier: ◆ Extended]
Chapter 45 · Arrays and strings · Intermediate · Pattern: Linear parser with early clamp · Target time: 20 min

Problem
-------
Convert a string to a signed 32-bit integer using these rules, in order:
1. Skip leading space characters ' ' (only spaces).
2. Read an optional single '+' or '-'.
3. Read ASCII digits '0'-'9' until the first non-digit or the end; ignore the rest.
4. No digits read -> 0. Otherwise apply the sign and clamp to [-2^31, 2^31 - 1].
(Resembles the well-known "String to Integer (atoi)" problem.)

Examples
--------
>>> solve("42")
42
>>> solve("   -0042abc")
-42
>>> solve("91283472332")
2147483647
>>> solve("words 987")
0

Constraints
-----------
- 0 <= len(s) <= 200 for the interview; the parser must stay O(n) even for 10^5 digits.
- s may contain any Unicode characters.

Hidden edge cases
-----------------
- "+-12", "-+12", "  +", "-": no digits after the sign -> 0.
- " - 5": a space after the sign stops parsing -> 0.
- Unicode digits like "٣" or "²": `str.isdigit()` and regex `\\d` accept them; the spec
  says ASCII only, so they stop parsing.
- "-2147483648" is exactly the minimum (no clamp); "2147483648" clamps to 2147483647.
- A long run of leading zeros ("000…0001") must not be treated as overflow.
- Tabs or newlines before the number are NOT skipped.

Hints
-----
1. Walk one index through the string: spaces, sign, digits — three phases.
2. Before `value = value * 10 + d`, check whether that would exceed the limit for the
   current sign; if so, return the clamped bound immediately.

Approach ladder
---------------
1. Accumulate, then clamp — build the full Python int from every digit, clamp at the
   end. Correct in Python, but each `*10 + d` on a growing big int costs O(length),
   so 10^5 digits is O(n^2); in fixed-width languages it overflows.
2. Optimal — clamp early: stop as soon as the value passes 2^31 (or 2^31 - 1 for
   positives). Every intermediate value stays below 2^31. O(n) time, O(1) space.
   We move up because it is linear and portable.
3. Regex one-liner — `re.match(r" *([+-]?[0-9]+)", s)` then clamp. Short, but `\\d`
   instead of `[0-9]` silently accepts Unicode digits.

Complexity
----------
Optimal: O(n) time, O(1) extra space.

Follow-ups
----------
- Return a parse error (exception) instead of 0 for invalid input.
- Parse floats with an optional exponent ("valid number" state machine).
- Support base prefixes 0x / 0b / 0o.

Common wrong answers
--------------------
- Using `s.strip()` or `s.lstrip()`, which also skip tabs and newlines the spec does not allow.
- Using `ch.isdigit()` — accepts '²' and other non-ASCII digits, and `int('²')` raises.
- Clamping positive overflow to 2^31 instead of 2^31 - 1.
- Accepting multiple signs.
"""
from __future__ import annotations

import re

INT_MAX = 2**31 - 1
INT_MIN = -(2**31)


def accumulate_then_clamp(s: str) -> int:
    i, n = 0, len(s)
    while i < n and s[i] == " ":
        i += 1
    sign = 1
    if i < n and s[i] in "+-":
        sign = -1 if s[i] == "-" else 1
        i += 1
    value = 0
    while i < n and "0" <= s[i] <= "9":
        value = value * 10 + (ord(s[i]) - 48)
        i += 1
    return max(INT_MIN, min(INT_MAX, sign * value))


def solve(s: str) -> int:
    """Three-phase scan; clamp the moment the value leaves the 32-bit range."""
    i, n = 0, len(s)
    while i < n and s[i] == " ":
        i += 1
    sign = 1
    if i < n and s[i] in "+-":
        sign = -1 if s[i] == "-" else 1
        i += 1
    limit = INT_MAX if sign == 1 else -INT_MIN
    value = 0
    while i < n and "0" <= s[i] <= "9":
        value = value * 10 + (ord(s[i]) - 48)
        if value > limit:
            return INT_MAX if sign == 1 else INT_MIN
        i += 1
    return sign * value


# Minimal interview version
def minimal(s):
    m = re.match(r" *([+-]?[0-9]+)", s)
    if not m:
        return 0
    return max(INT_MIN, min(INT_MAX, int(m.group(1))))


def main() -> None:
    cases = ["42", "   -0042abc", "91283472332", "words 987", "+-12", " - 5", "-",
             "-2147483648", "2147483648", "-91283472332", "\t7", "٣4", "  +0 12", ""]
    for s in cases:
        print(f"{ascii(s)} -> {solve(s)}")
    long_zeros = "0" * 100_000 + "7"
    print(f"100000 leading zeros then 7 -> {solve(long_zeros)}")
    print(f"accumulate version agrees: {all(accumulate_then_clamp(c) == solve(c) for c in cases)}")
    print(f"minimal agrees: {all(minimal(c) == solve(c) for c in cases)}")


if __name__ == "__main__":
    main()
