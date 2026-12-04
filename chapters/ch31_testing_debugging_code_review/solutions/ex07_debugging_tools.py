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

Approach ladder
---------------
1. Brute force — ``print`` everywhere, then delete the prints. O(n) lines of noise, easy to
   forget one, no levels.
2. Improved   — ``logging`` with levels and a named logger: turn detail on with
   ``setLevel(DEBUG)`` without editing code; lazy ``%`` args cost nothing when disabled.
3. Optimal    — logs to find *where*, then ``breakpoint()``/pdb to inspect *why* at that line,
   plus an invariant assert so the next regression fails at the cause, not later.
   Why move up: each rung narrows the search; together they replace guessing.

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
    stock = dict(stock)
    for i, (item, qty) in enumerate(orders):
        if not isinstance(qty, int) or qty == 0:
            raise ValueError(f"order {i}: quantity must be a non-zero int")
        have = stock.get(item, 0)
        if qty > have:                               # input check: always on, even with -O
            raise ValueError(f"order {i}: only {have} {item} left, cannot sell {qty}")
        stock[item] = have - qty
        log.debug("order %d: %s %+d -> %d left", i, item, -qty, stock[item])
    assert all(v >= 0 for v in stock.values()), stock  # invariant: a bug here is OUR bug
    return stock


def solve(stock: dict[str, int], orders: list[tuple[str, int]]) -> dict[str, int]:
    return apply_orders(stock, orders)


def capture_logs(func: Callable, *args: Any, level: int = logging.DEBUG) -> list[str]:
    buffer = io.StringIO()
    handler = logging.StreamHandler(buffer)
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    old_level, old_propagate = log.level, log.propagate
    log.addHandler(handler)
    log.setLevel(level)
    log.propagate = False                            # keep the root logger out of it
    try:
        func(*args)
    finally:
        log.removeHandler(handler)
        log.setLevel(old_level)
        log.propagate = old_propagate
    return buffer.getvalue().splitlines()


_PATH = re.compile(r"[^\s()<>]*[\\/]([\w.]+\.py)")


def pdb_transcript(func: Callable, args: tuple, commands: list[str]) -> list[str]:
    """Run func under pdb, feeding it ``commands``; return the normalised transcript."""
    out = io.StringIO()
    debugger = pdb.Pdb(stdin=io.StringIO("\n".join(commands) + "\n"), stdout=out, nosigint=True)
    debugger.use_rawinput = False
    debugger.runcall(func, *args)
    text = _PATH.sub(r"\1", out.getvalue())
    return [line.rstrip() for line in text.splitlines()]


def snapshot_breakpoints(func: Callable, *args: Any) -> list[tuple[str, dict[str, Any]]]:
    seen: list[tuple[str, dict[str, Any]]] = []

    def hook(*_a: Any, **_k: Any) -> None:
        frame = inspect.currentframe().f_back        # the function that called breakpoint()
        # deepcopy: a shallow copy shares `stock`, so later mutation would rewrite history
        seen.append((frame.f_code.co_name, copy.deepcopy(dict(frame.f_locals))))

    old = sys.breakpointhook
    sys.breakpointhook = hook
    try:
        func(*args)
    finally:
        sys.breakpointhook = old
    return seen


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
