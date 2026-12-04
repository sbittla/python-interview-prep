"""
Exercise 093 — N-th Number Built From Given Primes         [Tier: ◆ Extended]
Chapter 45 · Heaps · Intermediate · Pattern: K-way merge of generated streams · Target time: 25 min

Problem
-------
Given a list of distinct primes, a "smooth" number is a positive integer whose prime
factors all come from that list (1 counts, having no prime factors). Return the n-th
smooth number in increasing order, 1-indexed. (Resembles the well-known "Ugly Number
II" / "Super Ugly Number" problems.)

Examples
--------
>>> solve(10, [2, 3, 5])
12
>>> solve(1, [2, 7])
1
>>> solve(12, [2, 7, 13, 19])
32

Constraints
-----------
- 1 <= n <= 10^5
- 1 <= len(primes) <= 100; primes are distinct and sorted ascending.

Hidden edge cases
-----------------
- n == 1 is always 1.
- The same number has several factorisations (6 = 2 * 3 = 3 * 2); it must appear once.
- A single prime p: the answer is p ** (n - 1).

Hints
-----
1. Every smooth number after 1 is an earlier smooth number times one of the primes.
2. For each prime keep a pointer to the smallest earlier smooth number it has not
   yet multiplied. The next answer is the minimum of those products.
3. With many primes, find that minimum with a heap instead of scanning all of them.

Follow-ups
----------
- Is a given number smooth? (Divide out each prime.)
- Count smooth numbers <= X (DFS over exponents, or the same merge).
- Hamming numbers as an infinite generator.

Common wrong answers
--------------------
- Advancing only one pointer on ties, which emits 6 twice.
- Heap without a seen set, which also emits duplicates.
- Forgetting that 1 is the first smooth number.
"""
from __future__ import annotations

import heapq


def brute_force(n: int, primes: list[int]) -> int:
    """Test integers one by one."""
    raise NotImplementedError("TODO")


def heap_with_seen(n: int, primes: list[int]) -> int:
    """Pop the smallest, push all its multiples, skip repeats."""
    raise NotImplementedError("TODO")


def k_pointers(n: int, primes: list[int]) -> int:
    """One pointer per prime into the answer list; advance every pointer that ties."""
    raise NotImplementedError("TODO")


def solve(n: int, primes: list[int]) -> int:
    """Pointer heap: entries (product, prime index, pointer into ugly)."""
    raise NotImplementedError("TODO")


# Minimal interview version
def minimal(n, primes):
    raise NotImplementedError("TODO")


def main() -> None:
    cases = [(10, [2, 3, 5]), (1, [2, 7]), (12, [2, 7, 13, 19]), (5, [3]), (15, [2, 3, 5])]
    for n, primes in cases:
        print(f"n={n} primes={primes} -> {solve(n, primes)}")
    print(f"n=1690 primes=[2, 3, 5] -> {solve(1690, [2, 3, 5])}")
    first_100_primes = [p for p in range(2, 542) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
    print(f"n=100000 with the first {len(first_100_primes)} primes -> {solve(100_000, first_100_primes)}")
    print(f"brute force agrees: {all(brute_force(*c) == solve(*c) for c in cases)}")
    print(f"heap+seen agrees: {all(heap_with_seen(*c) == solve(*c) for c in cases)}")
    print(f"k pointers agree: {all(k_pointers(*c) == solve(*c) for c in cases)}")
    print(f"minimal: {minimal(10, [2, 3, 5])}")


if __name__ == "__main__":
    main()
