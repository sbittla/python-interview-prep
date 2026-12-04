"""
Exercise 03 — Infinite Generators: Fibonacci and Primes      [Tier: ★ Core]
Chapter 23 · Pattern: generators + islice · Target time: 15 min

Problem
-------
1. ``fibonacci()`` yields 0, 1, 1, 2, 3, 5, ... forever.
2. ``primes()`` yields 2, 3, 5, 7, 11, ... forever.
3. ``take(n, iterable)`` returns the first n items as a list (works on infinite iterators).

Examples
--------
>>> take(7, fibonacci())
[0, 1, 1, 2, 3, 5, 8]
>>> take(5, primes())
[2, 3, 5, 7, 11]

Constraints
-----------
- Generators must be lazy: producing k items costs only the work for k items.
- ``take`` with n <= 0 returns ``[]``.

Hints
-----
- ``itertools.islice(it, n)`` stops after n items; never call ``list()`` on an infinite generator.
- For primes, keep the primes found so far and test candidates only against primes p with p*p <= n.


Follow-ups
----------
- Write the incremental Sieve of Eratosthenes as a generator (``dict`` of next composites).
- How would you get the 1000th Fibonacci number without storing the first 999?
"""
from __future__ import annotations

from itertools import count, islice


def fibonacci():
    raise NotImplementedError("TODO")


def primes():
    raise NotImplementedError("TODO")


def primes_sieve():
    """Incremental sieve: maps each upcoming composite to the primes that produce it."""
    raise NotImplementedError("TODO")


def take(n: int, iterable) -> list:
    raise NotImplementedError("TODO")


def nth(iterable, n: int, default=None):
    """Return the n-th item (0-based) or default."""
    raise NotImplementedError("TODO")


def main() -> None:
    print("fibonacci:", take(12, fibonacci()))
    print("primes   :", take(12, primes()))
    print("sieve    :", take(12, primes_sieve()))
    print("agree on first 500:", take(500, primes()) == take(500, primes_sieve()))
    print("take(0)  :", take(0, fibonacci()))
    print("100th fibonacci (0-based):", nth(fibonacci(), 100))
    print("nth past end of finite iterable:", nth(iter([1, 2]), 5, "missing"))
    gen = fibonacci()
    print("same generator continues:", take(3, gen), take(3, gen))


if __name__ == "__main__":
    main()
