"""
Exercise 062 — Smallest Number After Deleting k Digits                [Tier: ★ Core]
Chapter 45 · Stacks and queues · Intermediate · Pattern: Monotonic increasing stack (greedy) · Target time: 20 min

Problem
-------
A non-negative integer is given as a string of digits. Delete exactly k digits (the rest
keep their order) so that the number that remains is as small as possible. Return it as a
string with no leading zeros; if nothing (or only zeros) remains, return "0".
(Resembles the well-known "Remove K Digits" problem.)

Examples
--------
>>> solve("1432219", 3)
'1219'
>>> solve("10200", 1)
'200'
>>> solve("10", 2)
'0'

Constraints
-----------
- 1 <= len(num) <= 10^5, 0 <= k <= len(num)
- num has no leading zeros unless it is "0".

Hidden edge cases
-----------------
- Digits already non-decreasing ("12345"): the deletions come off the end.
- Leading zeros after deletion ("10200" -> "0200" -> "200").
- k == len(num) -> "0".
- Long runs of equal digits ("1111", k=2): equal digits must not be popped.

Hints
-----
1. Compare two candidates that differ in one deleted digit: the leftmost position where
   they differ decides. So the leftmost "peak" (a digit bigger than the next) should go.
2. Keep a stack that is non-decreasing from bottom to top; pop while the top is larger than
   the incoming digit and you still have deletions left.

Approach ladder
---------------
1. Brute force — try every set of k positions (itertools.combinations) and take the
   minimum. O(C(n, k) * n): only for tiny inputs, but a perfect test oracle.
2. Improved — greedy, one deletion at a time: delete the first digit that is larger than
   its right neighbour (or the last digit). O(n * k) time.
3. Optimal — the same greedy done in one pass with a monotonic stack; each digit is pushed
   and popped at most once. O(n) time, O(n) space. We move up because rescanning from the
   start after every deletion repeats work the stack remembers.

Complexity
----------
Optimal: O(n) time, O(n) space.

Follow-ups
----------
- Largest number after deleting k digits (flip the comparison).
- Smallest subsequence containing each distinct letter exactly once (stack + "last seen").
- Pick k digits from two arrays to form the largest number (merge of two stack results).

Common wrong answers
--------------------
- Popping while top >= incoming (removes equal digits that should stay).
- Forgetting to trim from the end when the stack ends non-decreasing and k > 0.
- Returning "" instead of "0", or keeping leading zeros.
"""
from __future__ import annotations

from itertools import combinations


def _clean(digits: str) -> str:
    return digits.lstrip("0") or "0"


def brute_force(num: str, k: int) -> str:
    """Try every set of positions to delete (exponential; tests only)."""
    n = len(num)
    best = None
    for drop in combinations(range(n), k):
        dropped = set(drop)
        cand = _clean("".join(num[i] for i in range(n) if i not in dropped))
        if best is None or (len(cand), cand) < (len(best), best):
            best = cand
    return best


def greedy_one_at_a_time(num: str, k: int) -> str:
    """Delete the first 'peak' digit, k times. O(n * k)."""
    for _ in range(k):
        i = 0
        while i + 1 < len(num) and num[i] <= num[i + 1]:
            i += 1
        num = num[:i] + num[i + 1:]
    return _clean(num)


def solve(num: str, k: int) -> str:
    """Monotonic stack: pop larger digits while deletions remain."""
    stack: list[str] = []
    for d in num:
        while k and stack and stack[-1] > d:
            stack.pop()
            k -= 1
        stack.append(d)
    if k:
        del stack[-k:]                  # still non-decreasing: drop from the end
    return _clean("".join(stack))


# Minimal interview version
def minimal(num, k):
    st = []
    for d in num:
        while k and st and st[-1] > d:
            st.pop()
            k -= 1
        st.append(d)
    return "".join(st[:len(st) - k]).lstrip("0") or "0"


def main() -> None:
    cases = [("1432219", 3), ("10200", 1), ("10", 2), ("12345", 2), ("1111", 2),
             ("9", 0), ("100200", 1), ("54321", 3)]
    for num, k in cases:
        print(f"num={num!r:>10} k={k} -> {solve(num, k)!r}")
    big = "9" * 50_000 + "1" * 50_000
    print(f"100000 digits, k=50000 -> {solve(big, 50_000)[:5]}... length {len(solve(big, 50_000))}")
    print(f"minimal: {minimal('7654321', 6)!r}")


if __name__ == "__main__":
    main()
