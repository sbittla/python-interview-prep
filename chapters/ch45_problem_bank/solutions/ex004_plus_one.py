"""
Exercise 004 — Add One to a Digit Array                     [Tier: ◆ Extended]
Chapter 45 · Arrays and strings · Beginner · Pattern: Carry propagation · Target time: 10 min

Problem
-------
A non-negative integer is stored as a list of decimal digits, most significant first,
with no leading zeros (except the number 0 itself, stored as [0]). Return a NEW list
holding the digits of that number plus one; do not modify the input.
(Resembles the well-known "Plus One" problem.)

Examples
--------
>>> solve([1, 2, 3])
[1, 2, 4]
>>> solve([1, 9, 9])
[2, 0, 0]
>>> solve([9, 9])
[1, 0, 0]

Constraints
-----------
- 1 <= len(digits) <= 10^4
- 0 <= digits[i] <= 9

Hidden edge cases
-----------------
- All nines: the result is one digit longer.
- [0] -> [1].
- 10^4 digits: converting to int works in Python but is the move an interviewer
  wants you to avoid (other languages overflow; Python's int<->str conversion is
  quadratic and capped at 4300 digits by default since 3.11).

Hints
-----
1. Work from the last digit. When does the carry stop?
2. If you run off the front with a carry still pending, what must the answer look like?

Approach ladder
---------------
1. Convert — join the digits into an int, add one, split back. O(n) digits but
   O(n^2) big-int conversion and it hits Python's int-string limit for very long
   inputs; not allowed in fixed-width languages.
2. Optimal — walk from the right: a 9 becomes 0 and the carry continues; any other
   digit is incremented and we stop. If every digit was 9, prepend a 1.
   O(n) time worst case (O(1) amortised for random input), O(n) for the output copy.

Complexity
----------
Optimal: O(n) time, O(n) space for the returned list (O(1) extra beyond the output).

Follow-ups
----------
- Add two digit arrays (schoolbook addition with carry).
- Add one to a number stored as a linked list (see Chapter 45 ex054 for the addition idea).
- Subtract one (borrow propagation; strip a new leading zero).

Common wrong answers
--------------------
- Mutating the caller's list when a copy was requested.
- Forgetting the all-nines case and returning [0, 0].
- Using `int("".join(map(str, digits)))` on 10^4 digits — raises ValueError on
  Python 3.11+ (int max str digits) and is not the intended skill anyway.
"""
from __future__ import annotations


def via_int(digits: list[int]) -> list[int]:
    """Convert to int and back (fine only for short inputs)."""
    return [int(c) for c in str(int("".join(map(str, digits))) + 1)]


def solve(digits: list[int]) -> list[int]:
    """Carry from the right; stop at the first digit that is not 9."""
    out = list(digits)
    for i in range(len(out) - 1, -1, -1):
        if out[i] < 9:
            out[i] += 1
            return out
        out[i] = 0
    return [1] + out


# Minimal interview version
def minimal(digits):
    d = digits[:]
    i = len(d) - 1
    while i >= 0 and d[i] == 9:
        d[i] = 0
        i -= 1
    if i < 0:
        return [1] + d
    d[i] += 1
    return d


def main() -> None:
    for digits in ([1, 2, 3], [1, 9, 9], [9, 9], [0], [9], [4, 3, 2, 1]):
        print(f"{digits} + 1 -> {solve(digits)}")
    big = [9] * 10_000
    out = solve(big)
    print(f"10000 nines + 1 -> length {len(out)}, first digit {out[0]}, rest all zero: {not any(out[1:])}")
    original = [1, 9]
    solve(original)
    print(f"input unchanged: {original == [1, 9]}")
    print(f"minimal agrees: {minimal([2, 9, 9]) == solve([2, 9, 9])}")


if __name__ == "__main__":
    main()
