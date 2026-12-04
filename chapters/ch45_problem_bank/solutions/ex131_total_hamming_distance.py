"""
Exercise 131 — Sum of Hamming Distances Over All Pairs       [Tier: ◆ Extended]
Chapter 45 · Bit manipulation and math · Intermediate · Pattern: Per-bit counting (ones x zeros) · Target time: 15 min

Problem
-------
The Hamming distance of two non-negative integers is the number of bit positions where
they differ. Given a list nums, return the sum of the Hamming distances over all
unordered pairs (i < j). (Resembles the well-known "Total Hamming Distance" problem.)

Examples
--------
>>> solve([4, 14, 2])
6
>>> solve([4, 14, 4])
4
>>> solve([7])
0

Constraints
-----------
- 0 <= len(nums) <= 10^5
- 0 <= nums[i] < 2^31

Hidden edge cases
-----------------
- Fewer than two numbers: 0.
- Duplicates contribute 0 to each other but still pair with everyone else.
- The answer can reach about 31 * (10^5)^2 / 4 ~ 7.75 * 10^10: beyond 32-bit ints in
  other languages.

Hints
-----
1. Swap the order of summation: sum over bit positions, then over pairs.
2. At one bit position, a pair differs exactly when one has a 1 and the other a 0.
3. With c ones out of n numbers, that position contributes c * (n - c).

Approach ladder
---------------
1. Brute force — every pair, popcount of a ^ b. O(n^2 * B) time (B = 31), O(1) space.
   10^10 operations for n = 10^5.
2. Optimal — for each of the B bit positions count the ones c and add c * (n - c).
   O(n * B) time, O(1) space. We move up because pairs are never enumerated.

Complexity
----------
Optimal: O(n * B) time with B = 31, O(1) extra space.

Follow-ups
----------
- Sum of a ^ b over all pairs (weight each bit's c * (n - c) by 2^bit).
- Sum of Hamming distances between all pairs of equal-length strings over an alphabet
  (per position: pairs minus pairs with equal symbols).

Common wrong answers
--------------------
- Counting ordered pairs (double the answer).
- Iterating only over bits of max(nums) but computing max of an empty list.
- Using bin(a ^ b).count("1") in the O(n^2) loop and calling it optimal.
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> int:
    total = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            total += bin(nums[i] ^ nums[j]).count("1")
    return total


def solve(nums: list[int]) -> int:
    """Each bit position contributes ones * zeros differing pairs."""
    n = len(nums)
    width = max(nums, default=0).bit_length()
    total = 0
    for bit in range(width):
        ones = sum((x >> bit) & 1 for x in nums)
        total += ones * (n - ones)
    return total


# Minimal interview version
def minimal(nums):
    n = len(nums)
    return sum(c * (n - c) for c in (sum(x >> b & 1 for x in nums) for b in range(31)))


def main() -> None:
    for nums in ([4, 14, 2], [4, 14, 4], [7], [], [0, 2**31 - 1], [1, 2, 3, 4, 5, 6, 7, 8]):
        print(f"{nums} -> {solve(nums)}")
    sample = [13, 8, 27, 3, 27, 0, 6, 19, 1]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")
    big = list(range(100_000))
    print(f"n=100000 (0..99999) -> {solve(big)}")


if __name__ == "__main__":
    main()
