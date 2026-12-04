"""
Exercise 06 — Windowed Iteration and Moving Average            [Tier: ★ Core]
Chapter 23 · Pattern: deque(maxlen) sliding window · Target time: 15 min

Problem
-------
1. ``windowed(iterable, n)`` yields overlapping tuples of n consecutive items. If the input has
   fewer than n items, yield nothing. ``n < 1`` raises ``ValueError``.
2. ``moving_average(iterable, n)`` yields the mean of each window, rounded to 2 decimals,
   using O(1) work per item.

Examples
--------
>>> list(windowed([1, 2, 3, 4], 2))
[(1, 2), (2, 3), (3, 4)]
>>> list(moving_average([1, 2, 3, 4, 5], 3))
[2.0, 3.0, 4.0]

Constraints
-----------
- Input can be any iterable (possibly a generator); memory O(n).

Hints
-----
- ``collections.deque(maxlen=n)`` drops the oldest item automatically on append.
- For the average keep a running sum: add the new item, subtract the one that falls out.


Follow-ups
----------
- ``itertools.pairwise`` (3.10+) is the n == 2 special case.
- How would you compute a moving *median*? (two heaps with lazy deletion, or a sorted list)
"""
from __future__ import annotations

from collections import deque
from itertools import islice, pairwise
from typing import Iterable, Iterator


def windowed_slicing(seq: list, n: int) -> list[tuple]:
    raise NotImplementedError("TODO")


def windowed(iterable: Iterable, n: int) -> Iterator[tuple]:
    raise NotImplementedError("TODO")


def moving_average_naive(seq: list[float], n: int) -> list[float]:
    raise NotImplementedError("TODO")


def moving_average(iterable: Iterable[float], n: int) -> Iterator[float]:
    raise NotImplementedError("TODO")


def main() -> None:
    print("slicing :", windowed_slicing([1, 2, 3, 4, 5], 3))
    print("deque   :", list(windowed(range(1, 6), 3)))
    print("too short:", list(windowed([1, 2], 3)))
    print("n == 1  :", list(windowed("abc", 1)))
    print("pairwise equals windowed(...,2):",
          list(pairwise("abcd")) == list(windowed("abcd", 2)))
    prices = [10, 11, 12, 13, 12, 11, 15, 18]
    print("moving avg naive  :", moving_average_naive(prices, 3))
    print("moving avg running:", list(moving_average(prices, 3)))
    gen = (x % 7 for x in range(12))
    print("from generator:", list(moving_average(gen, 4)))


if __name__ == "__main__":
    main()
