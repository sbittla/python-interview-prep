"""
Exercise 132 — Largest XOR of Any Two Numbers                  [Tier: ◆ Extended]
Chapter 45 · Bit manipulation and math · Advanced · Pattern: Greedy bit-by-bit with prefix set / binary trie · Target time: 30 min

Problem
-------
Given a non-empty list of non-negative integers, return the maximum of nums[i] ^ nums[j]
over all pairs i <= j (a number with itself gives 0). (Resembles the well-known
"Maximum XOR of Two Numbers in an Array" problem.)

Examples
--------
>>> solve([3, 10, 5, 25, 2, 8])
28
>>> solve([0])
0
>>> solve([14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70])
127

Constraints
-----------
- 1 <= len(nums) <= 2 * 10^5
- 0 <= nums[i] < 2^31

Hidden edge cases
-----------------
- One number, or all numbers equal: 0.
- The best pair may not include the largest number.
- Zero in the list pairs with the largest number for XOR = max(nums) at least.

Hints
-----
1. Build the answer from the top bit down: a 1 at a higher bit beats anything below it.
2. To test "can the answer start with prefix p?", put every number's prefix in a set;
   p is achievable iff some prefix a has a ^ p also in the set (since a ^ b = p <=>
   b = a ^ p).
3. A binary trie answers "best partner for x" by walking toward the opposite bit.

Approach ladder
---------------
1. Brute force — XOR every pair. O(n^2) time, O(1) space; 4 * 10^10 pairs at the limit.
2. Binary trie — insert each number's bits (high to low); for each number walk the
   trie preferring the opposite bit. O(n * B) time, O(n * B) space.
3. Optimal — prefix set: for bit from high to low, try candidate = answer | (1 << bit)
   and check it with a set of prefixes. O(n * B) time, O(n) space. We move up from the
   trie because a set of ints is far lighter than B nodes per number in Python.

Complexity
----------
Optimal: O(n * B) time (B = bit length of max), O(n) space.

Follow-ups
----------
- Queries (x, limit): max x ^ a over a <= limit — sort queries offline, insert into the
  trie as the limit grows.
- Maximum XOR of a subarray: run the same idea on prefix XORs.
- See also Chapter 21 ex05 (single number) for XOR's cancellation identities.

Common wrong answers
--------------------
- Greedily pairing the largest number with something (the best pair may skip it).
- Starting from bit 30 for every input but building prefixes with the wrong shift.
- In the trie, walking toward the SAME bit (that minimises XOR).
"""
from __future__ import annotations


def brute_force(nums: list[int]) -> int:
    return max(a ^ b for i, a in enumerate(nums) for b in nums[i:])


def trie_max_xor(nums: list[int]) -> int:
    """Binary trie of the bits, high to low; walk toward opposite bits."""
    width = max(nums).bit_length()
    root: dict = {}
    for x in nums:
        node = root
        for bit in range(width - 1, -1, -1):
            node = node.setdefault((x >> bit) & 1, {})
    best = 0
    for x in nums:
        node = root
        cur = 0
        for bit in range(width - 1, -1, -1):
            want = 1 - ((x >> bit) & 1)
            if want in node:
                cur |= 1 << bit
                node = node[want]
            else:
                node = node[1 - want]
        best = max(best, cur)
    return best


def solve(nums: list[int]) -> int:
    """Fix the answer one bit at a time, testing each candidate with a prefix set."""
    answer = 0
    for bit in range(max(nums).bit_length() - 1, -1, -1):
        prefixes = {x >> bit for x in nums}
        candidate = (answer << 1) | 1          # answer's prefix with this bit set
        if any(candidate ^ p in prefixes for p in prefixes):
            answer = candidate
        else:
            answer <<= 1
    return answer


# Minimal interview version
def minimal(nums):
    ans = 0
    for b in range(max(nums).bit_length() - 1, -1, -1):
        pre = {x >> b for x in nums}
        ans = ans << 1 | any((ans << 1 | 1) ^ p in pre for p in pre)
    return ans


def main() -> None:
    for nums in ([3, 10, 5, 25, 2, 8], [0], [14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70],
                 [8, 8, 8], [0, 2**31 - 1], [1, 2, 4, 8, 16]):
        print(f"{nums} -> {solve(nums)}")
    sample = [37, 12, 99, 64, 3, 58, 91, 18]
    print(f"brute force agrees: {brute_force(sample) == solve(sample)}")
    print(f"trie agrees: {trie_max_xor(sample) == solve(sample)}")
    print(f"minimal version: {minimal(sample)}")


if __name__ == "__main__":
    main()
