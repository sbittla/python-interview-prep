"""
Exercise 100 — Restore IPv4 Addresses From a Digit String    [Tier: ★ Core]
Chapter 45 · Recursion and backtracking · Intermediate · Pattern: Segmenting backtracking with pruning · Target time: 20 min

Problem
-------
Someone stripped the dots out of an IPv4 address and left you only the digit string.
Return every valid address it could have been, in sorted order. A valid address has
exactly four parts separated by dots; each part is a whole number from 0 to 255 written
without leading zeros ("0" is fine, "00" and "01" are not). You may not reorder or drop
digits. (Resembles the well-known "Restore IP Addresses" problem.)

Examples
--------
>>> solve("25525511135")
['255.255.11.135', '255.255.111.35']
>>> solve("0000")
['0.0.0.0']
>>> solve("101023")
['1.0.10.23', '1.0.102.3', '10.1.0.23', '10.10.2.3', '101.0.2.3']

Constraints
-----------
- 0 <= len(s) <= 20; s contains only the digits 0-9.

Hidden edge cases
-----------------
- Fewer than 4 or more than 12 digits: no address is possible, return [].
- "010010": parts like "01" are invalid, but "0" followed by "10" is fine.
- "256" is too large even though it has three digits.

Hints
-----
1. Each part has 1, 2 or 3 digits, so at each step there are at most three choices.
2. Prune: with p parts still to place, the remaining digits must number between p and 3p.

Approach ladder
---------------
1. Brute force — choose the three dot positions among the len(s)-1 gaps
   (itertools.combinations) and validate the four parts. O(n^3) candidates, each checked
   in O(n): O(n^4) time, O(n) space. Acceptable for tiny inputs, but it validates
   thousands of hopeless splits and does not generalise.
2. Optimal — backtracking that cuts a 1-3 digit part, validates it immediately, and prunes
   when the remaining length cannot fit the remaining parts. At most 3^4 = 81 leaves:
   O(1) time and space for the bounded input (O(3^4 * n) in general). We move up because
   invalid prefixes are abandoned early and the same template handles "k parts".

Complexity
----------
Optimal: O(3^4 * n) = O(n) time, O(n) space for the path; the input is effectively capped at 12.

Follow-ups
----------
- Generalise to k parts with a configurable range (e.g. IPv6-like hex groups).
- Return only the count of valid addresses (a small DP over position and parts used).
- Validate a dotted string instead of restoring one.

Common wrong answers
--------------------
- Accepting "00" or "01" as a part.
- Forgetting that the last part must use all remaining digits.
- Comparing parts as strings ("99" > "255" lexicographically).
"""
from __future__ import annotations

from itertools import combinations


def _valid(part: str) -> bool:
    return 1 <= len(part) <= 3 and (part == "0" or part[0] != "0") and int(part) <= 255


def brute_force(s: str) -> list[str]:
    """Try every placement of three dots."""
    out = []
    for i, j, k in combinations(range(1, len(s)), 3):
        parts = [s[:i], s[i:j], s[j:k], s[k:]]
        if all(_valid(p) for p in parts):
            out.append(".".join(parts))
    return sorted(out)


def solve(s: str) -> list[str]:
    """Backtracking: cut 1-3 digit parts, prune on remaining length."""
    out: list[str] = []
    parts: list[str] = []

    def backtrack(start: int) -> None:
        left = 4 - len(parts)
        remaining = len(s) - start
        if left == 0:
            if remaining == 0:
                out.append(".".join(parts))
            return
        if not left <= remaining <= 3 * left:
            return
        for size in (1, 2, 3):
            part = s[start:start + size]
            if len(part) == size and _valid(part):
                parts.append(part)
                backtrack(start + size)
                parts.pop()

    backtrack(0)
    return sorted(out)


# Minimal interview version
def minimal(s):
    res = []

    def go(i, acc):
        if len(acc) == 4:
            if i == len(s):
                res.append(".".join(acc))
            return
        for n in (1, 2, 3):
            p = s[i:i + n]
            if len(p) == n and (p == "0" or p[0] != "0") and int(p) < 256:
                go(i + n, acc + [p])

    go(0, [])
    return sorted(res)


def main() -> None:
    for s in ("25525511135", "0000", "101023", "010010", "1111", "123", "1234567890123", ""):
        print(f"{s!r:16} -> {solve(s)}")
    print(f"brute force agrees: {brute_force('172162541') == solve('172162541')}")
    print(f"minimal agrees: {minimal('19216811') == solve('19216811')}")


if __name__ == "__main__":
    main()
