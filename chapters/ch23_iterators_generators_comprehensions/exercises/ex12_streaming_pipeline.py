"""
Exercise 12 — A Composable Streaming Pipeline                  [Tier: ◆ Extended]
Chapter 23 · Pattern: lazy method-chained stages · Target time: 35 min

Problem
-------
Build a small ``Stream`` class that wraps any iterable and offers lazy, chainable stages:

- ``map(fn)``, ``filter(pred)``, ``take(n)``, ``batch(n)`` (lists of up to n), ``window(n)``
  (overlapping tuples) — each returns a *new* ``Stream`` and does no work yet;
- terminal operations ``to_list()``, ``count()``, ``group_count(key)`` (dict sorted by key) that
  actually pull data.

Each ``Stream`` records how many items its stage has emitted in ``self.emitted`` so you can prove
laziness. Then use it on ``data/app.log`` to compute, per minute, ``(total, errors)`` and the first
two slow requests (>= 500 ms), reading no more lines than necessary.

Examples
--------
>>> Stream(range(10)).map(lambda x: x * x).filter(lambda x: x % 2).take(3).to_list()
[1, 9, 25]

Constraints
-----------
- No stage may call ``list()`` on its upstream (``batch``/``window`` buffer at most n items).

Hints
-----
- Store a generator in ``self._source``; each stage method builds a new generator over it.
- Increment ``emitted`` inside a wrapper generator: ``for x in gen: self.emitted += 1; yield x``.
- ``take`` = ``itertools.islice``; ``batch`` and ``window`` are Exercises 05 and 06.


Follow-ups
----------
- How would you add a ``tee`` (fan-out to two consumers)? What does ``itertools.tee`` buffer?
- How would this become parallel? (``concurrent.futures`` map per batch — Chapter 28)
"""
from __future__ import annotations

from collections import Counter, deque
from itertools import islice
from pathlib import Path
from typing import Callable, Iterable, Iterator

LOG = Path(__file__).resolve().parent.parent / "data" / "app.log"


class Stream:
    def __init__(self, source: Iterable) -> None:
        self._source = iter(source)
        self.emitted = 0

    def __iter__(self) -> Iterator:
        raise NotImplementedError("TODO")

    def map(self, fn: Callable) -> "Stream":
        raise NotImplementedError("TODO")

    def filter(self, pred: Callable) -> "Stream":
        raise NotImplementedError("TODO")

    def take(self, n: int) -> "Stream":
        raise NotImplementedError("TODO")

    def batch(self, n: int) -> "Stream":
        raise NotImplementedError("TODO")

    def window(self, n: int) -> "Stream":
        raise NotImplementedError("TODO")

    def to_list(self) -> list:
        raise NotImplementedError("TODO")

    def count(self) -> int:
        raise NotImplementedError("TODO")

    def group_count(self, key: Callable) -> dict:
        raise NotImplementedError("TODO")


def parse(line: str) -> dict | None:
    parts = line.split()
    if len(parts) != 6 or not parts[5].isdecimal():
        return None
    ts, level, method, path, status, ms = parts
    return {"minute": ts[11:16], "level": level, "path": path, "ms": int(ms)}


def log_records(path: Path = LOG) -> Stream:
    raise NotImplementedError("TODO")


def per_minute(path: Path = LOG) -> dict[str, tuple[int, int]]:
    raise NotImplementedError("TODO")


def main() -> None:
    src = Stream(range(10))
    squares = src.map(lambda x: x * x)
    odd = squares.filter(lambda x: x % 2)
    first3 = odd.take(3)
    print("nothing pulled yet:", src.emitted, squares.emitted, odd.emitted)
    print("result:", first3.to_list())
    print("pulled from source:", src.emitted, "| squares:", squares.emitted,
          "| odd:", odd.emitted)

    print("batches:", Stream("abcdefg").batch(3).to_list())
    print("windows:", Stream([1, 2, 3, 4]).window(3).to_list())
    print("count:", Stream(range(100)).filter(lambda x: x % 7 == 0).count())

    print("per minute (total, errors):", per_minute())
    print("levels:", log_records().group_count(lambda r: r["level"]))

    # Laziness on a real file: stop after the first two slow requests.
    with open(LOG, encoding="utf-8") as f:
        total_lines = sum(1 for _ in f)
    with open(LOG, encoding="utf-8") as f:
        raw = Stream(f)
        recs = raw.map(parse).filter(lambda r: r is not None)
        slow2 = recs.filter(lambda r: r["ms"] >= 500).take(2).to_list()
    print("first two slow:", [(r["minute"], r["path"], r["ms"]) for r in slow2])
    print(f"lines read to find them: {raw.emitted} of {total_lines}")


if __name__ == "__main__":
    main()
