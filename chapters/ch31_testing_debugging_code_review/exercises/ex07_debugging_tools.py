"""
Exercise 07 — Debugging Tools: logging, assertions, pdb, breakpoint()   [Tier: ★ Core]
Chapter 31 · Pattern: observe state without guessing · Target time: 30 min

Problem
-------
``apply_orders_buggy(stock, orders)`` processes ``(item, qty)`` orders against a stock dict.
Positive qty is a sale, negative qty a return. After a busy day one item's stock is negative.
Find which order caused it with four tools, each wrapped in a function so it can be tested:

1. ``capture_logs(func, *args, level)`` — run ``func`` with the ``"inventory"`` logger sending
   ``LEVEL name: message`` lines to a ``StringIO``; return the lines. The code under test logs
   with lazy ``%`` arguments: ``log.debug("%s -> %d", item, left)``.
2. ``apply_orders`` — the fix: input errors raise ``ValueError`` (never ``assert``: ``python -O``
   strips asserts); an ``assert`` guards the internal invariant "no stock below zero".
3. ``pdb_transcript(func, args, commands)`` — drive a real ``pdb.Pdb`` with scripted commands
   (``n``, ``p expr``, ``c``) and return its output with file paths reduced to base names.
4. ``snapshot_breakpoints(func, *args)`` — install a ``sys.breakpointhook`` that records the
   caller's function name and locals each time ``breakpoint()`` runs; restore the old hook.

Examples
--------
>>> apply_orders_buggy({"pen": 2}, [("pen", 1), ("pen", 3)])
{'pen': -2}
>>> apply_orders({"pen": 2}, [("pen", 1), ("pen", 3)])
Traceback (most recent call last):
ValueError: order 1: only 1 pen left, cannot sell 3

Constraints
-----------
- Deterministic output: no timestamps or absolute paths in captured logs or transcripts.

Hints
-----
- ``logging.StreamHandler(io.StringIO())`` with a ``Formatter``; restore the logger after.
- ``pdb.Pdb(stdin=io.StringIO(cmds), stdout=out)``, set ``use_rawinput = False``, then
  ``runcall(func, *args)``. Strip directories from paths so the output is stable.
- Replace ``sys.breakpointhook``; inside the hook ``inspect.currentframe().f_back`` is the caller.
  Deep-copy its locals or later mutation rewrites your snapshots.

Follow-ups
----------
- ``PYTHONBREAKPOINT=0`` turns every ``breakpoint()`` into a no-op (read at each call).
- ``python -m pdb -c continue script.py`` stops at the crash (post-mortem); in code use
  ``pdb.post_mortem(exc.__traceback__)``.
- Logging setup belongs to the application entry point, not to library modules (see §26.8).
"""
from __future__ import annotations

import copy
import inspect
import io
import logging
import pdb
import re
import sys
from collections.abc import Callable
from typing import Any

log = logging.getLogger("inventory")


def apply_orders_buggy(stock: dict[str, int], orders: list[tuple[str, int]],
                       debug: bool = False) -> dict[str, int]:
    stock = dict(stock)
    for i, (item, qty) in enumerate(orders):
        stock[item] = stock.get(item, 0) - qty       # BUG: never checks what is left
        log.debug("order %d: %s %+d -> %d left", i, item, -qty, stock[item])
        if debug:
            breakpoint()
    return stock


def apply_orders(stock: dict[str, int], orders: list[tuple[str, int]]) -> dict[str, int]:
    raise NotImplementedError("TODO")


def solve(stock: dict[str, int], orders: list[tuple[str, int]]) -> dict[str, int]:
    return apply_orders(stock, orders)


def capture_logs(func: Callable, *args: Any, level: int = logging.DEBUG) -> list[str]:
    raise NotImplementedError("TODO")


_PATH = re.compile(r"[^\s()<>]*[\\/]([\w.]+\.py)")


def pdb_transcript(func: Callable, args: tuple, commands: list[str]) -> list[str]:
    """Run func under pdb, feeding it ``commands``; return the normalised transcript."""
    raise NotImplementedError("TODO")


def snapshot_breakpoints(func: Callable, *args: Any) -> list[tuple[str, dict[str, Any]]]:
    raise NotImplementedError("TODO")


def _mean_of_evens(xs: list[int]) -> float:
    evens = [x for x in xs if x % 2 == 0]
    total = sum(evens)
    return total / len(xs)                           # BUG: should divide by len(evens)


STOCK = {"pen": 5, "ink": 2}
ORDERS = [("pen", 2), ("ink", 1), ("pen", -1), ("ink", 2), ("pen", 3)]


def main() -> None:
    print("1. logging at DEBUG shows where stock goes negative:")
    for line in capture_logs(apply_orders_buggy, STOCK, ORDERS):
        print("  ", line)
    print("   at WARNING the same run logs", len(capture_logs(apply_orders_buggy, STOCK, ORDERS,
                                                              level=logging.WARNING)), "lines")

    print("2. the fix rejects the bad order:")
    try:
        apply_orders(STOCK, ORDERS)
    except ValueError as exc:
        print("   ValueError:", exc)
    print("   valid orders:", apply_orders(STOCK, ORDERS[:3]))

    print("3. scripted pdb session on _mean_of_evens([1, 2, 3, 4]):")
    for line in pdb_transcript(_mean_of_evens, ([1, 2, 3, 4],),
                               ["n", "n", "p evens, total", "p len(xs), len(evens)", "c"]):
        print("  ", line)

    print("4. breakpoint() with a recording hook:")
    snaps = snapshot_breakpoints(apply_orders_buggy, STOCK, ORDERS, True)
    first_bad = next(s for s in snaps if min(s[1]["stock"].values()) < 0)
    print(f"   {len(snaps)} stops; first negative stock at order {first_bad[1]['i']}: "
          f"{first_bad[1]['item']} qty {first_bad[1]['qty']} -> {first_bad[1]['stock']}")


if __name__ == "__main__":
    main()
