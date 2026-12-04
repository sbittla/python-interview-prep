"""
Exercise 10 — Radix Sort (LSD)                                     [Tier: ○ Reference]
Chapter 11 · Pattern: digit-by-digit stable counting sort · Target time: 20 min

Problem
-------
Sort a list of integers (possibly negative) with least-significant-digit radix
sort in base 10, using a stable counting sort per digit. Also sort a list of
equal-length lowercase strings with the same idea (character positions from
right to left).

Examples
--------
>>> solve([170, 45, 75, 90, 802, 24, 2, 66])
[2, 24, 45, 66, 75, 90, 170, 802]
>>> solve([3, -10, 0, -2, 7])
[-10, -2, 0, 3, 7]

Constraints
-----------
- d = number of digits of the largest absolute value; base b = 10.

Hints
-----
- One pass = stable counting sort on digit (x // exp) % 10.
- Process digits from least significant to most significant.
- Inclusive prefix sums give END slots; fill right to left to stay stable.
- Negatives: sort their absolute values, reverse, negate, put them first.

Wrong-but-tempting
------------------
- Processing digits most-significant first with the same stable passes: the
  LAST pass dominates, so the list ends up sorted by the units digit only
  (see wrong_msd_passes).
- An unstable per-digit pass (e.g. filling left to right with END slots):
  later passes scramble the order earlier passes established.
- `while max(nums) // exp > 0` on a list containing negatives: // floors
  towards -infinity, so digits of negative numbers come out wrong. Split by sign.

Follow-ups
----------
- Negative numbers: sort negatives by absolute value and reverse them, then
  append the sorted non-negatives (done here), or add an offset.
- MSD radix sort (most significant first) suits variable-length strings and
  can stop early; it is recursive bucketing.
"""
from __future__ import annotations


def counting_pass(nums: list[int], exp: int, base: int = 10) -> list[int]:
    """Stable sort of non-negative nums by digit (num // exp) % base."""
    raise NotImplementedError("TODO")


def radix_sort_non_negative(nums: list[int], trace: list[str] | None = None) -> list[int]:
    raise NotImplementedError("TODO")


def wrong_msd_passes(nums: list[int]) -> list[int]:
    """Wrong-but-tempting: LSD passes run in MSD order."""
    if not nums:
        return []
    exps, exp = [], 1
    while max(nums) // exp > 0:
        exps.append(exp)
        exp *= 10
    out = list(nums)
    for e in reversed(exps):                 # bug: most significant digit first
        out = counting_pass(out, e)
    return out


def solve(nums: list[int]) -> list[int]:
    raise NotImplementedError("TODO")


def radix_sort_strings(words: list[str]) -> list[str]:
    """LSD radix for equal-length lowercase words."""
    raise NotImplementedError("TODO")


def main() -> None:
    data = [170, 45, 75, 90, 802, 24, 2, 66]
    trace: list[str] = []
    print("input:", data)
    result = radix_sort_non_negative(data, trace)
    print("\n".join(trace))
    print("result:", result)
    print("wrong_msd_passes:", wrong_msd_passes(data))
    mixed = [3, -10, 0, -2, 7, -100, 55]
    print("with negatives:", solve(mixed), "| ok:", solve(mixed) == sorted(mixed))
    words = ["dab", "cab", "fad", "bad", "dad", "ebb", "ace", "add", "fed", "bed", "fee", "bee"]
    print("strings:", radix_sort_strings(words))
    print("edge cases:", solve([]), solve([0]), solve([5, 5, 0]))


if __name__ == "__main__":
    main()
