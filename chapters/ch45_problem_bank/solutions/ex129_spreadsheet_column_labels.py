"""
Exercise 129 — Spreadsheet Column Labels Both Ways            [Tier: ★ Core]
Chapter 45 · Bit manipulation and math · Beginner · Pattern: Bijective base-26 · Target time: 10 min

Problem
-------
Spreadsheet columns are labelled A, B, ..., Z, AA, AB, ..., AZ, BA, ..., ZZ, AAA, ...
Write `solve(n)` that turns a 1-based column number into its label, and
`label_to_number(label)` that does the reverse. (Combines the well-known "Excel Sheet
Column Title" and "Excel Sheet Column Number" problems.)

Examples
--------
>>> solve(1), solve(26), solve(27), solve(52), solve(702), solve(703)
('A', 'Z', 'AA', 'AZ', 'ZZ', 'AAA')
>>> label_to_number("AB")
28

Constraints
-----------
- 1 <= n <= 2^31 - 1
- label is 1..7 uppercase letters A-Z.

Hidden edge cases
-----------------
- Multiples of 26 (26 -> "Z", 52 -> "AZ", 702 -> "ZZ"): plain base 26 would emit a
  zero digit here.
- There is no digit for zero: this is a bijective numeral system.
- Round trip: label_to_number(solve(n)) == n for every n.

Hints
-----
1. Reading a label is ordinary positional notation: value = value * 26 + (letter + 1).
2. Writing one: subtract 1 BEFORE taking n % 26, so 'Z' comes out as 25 and carries
   correctly.

Approach ladder
---------------
1. Brute force — count through the labels in order (increment a label like an
   odometer) until you reach n. O(n) time; only for small n, but it defines the order
   and is our referee.
2. Optimal — repeat `n -= 1; digit = n % 26; n //= 26`, then reverse the letters.
   O(log_26 n) time and space. We move up because n can be two billion.

Complexity
----------
Optimal: O(log n) time, O(log n) space for the label.

Follow-ups
----------
- Labels like "AA1:ZZ99" (parse a whole cell range).
- Any alphabet size k (same code with 26 replaced by k).

Common wrong answers
--------------------
- `n % 26` then `n //= 26` without the minus one: 26 comes out as "A@" (chr(64 + 0)).
- Building the string by prepending in a loop (quadratic for long labels; fine here,
  but say so) or forgetting to reverse.
- Using ord(c) - ord('A') (0-based) when reading labels.
"""
from __future__ import annotations

from string import ascii_uppercase as LETTERS


def _next_label(label: list[int]) -> list[int]:
    """Increment an odometer whose digits run 0..25 with no zero-length carry."""
    i = len(label) - 1
    while i >= 0 and label[i] == 25:
        label[i] = 0
        i -= 1
    if i < 0:
        return [0] + label
    label[i] += 1
    return label


def brute_force(n: int) -> str:
    """Step through the labels A, B, ..., Z, AA, ... until the n-th."""
    label = [0]
    for _ in range(n - 1):
        label = _next_label(label)
    return "".join(LETTERS[d] for d in label)


def label_to_number(label: str) -> int:
    value = 0
    for ch in label:
        value = value * 26 + (ord(ch) - ord("A") + 1)
    return value


def solve(n: int) -> str:
    """Bijective base 26: shift to 0-based before each digit."""
    out = []
    while n > 0:
        n, digit = divmod(n - 1, 26)
        out.append(LETTERS[digit])
    return "".join(reversed(out))


# Minimal interview version
def minimal(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def main() -> None:
    for n in (1, 26, 27, 28, 52, 701, 702, 703, 18278, 2**31 - 1):
        label = solve(n)
        print(f"{n:>10} -> {label:<7} -> {label_to_number(label)}")
    print(f"brute force agrees up to 1000: {all(brute_force(n) == solve(n) for n in range(1, 1001))}")
    print(f"minimal version: {minimal(16384)}")


if __name__ == "__main__":
    main()
