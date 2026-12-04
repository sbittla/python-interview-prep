"""
Exercise 05 — Testable Time and Randomness via Injection   [Tier: ★ Core]
Chapter 31 · Pattern: dependency injection, fakes vs patch · Target time: 25 min

Problem
-------
Implement a token-bucket ``RateLimiter(capacity, refill_per_sec, clock=time.monotonic)``:
the bucket starts full; ``allow()`` spends one token and returns True, or returns False when
empty; tokens refill continuously at ``refill_per_sec`` up to ``capacity``.

Also implement ``backoff_delays(attempts, base, cap, rng)`` returning "full jitter"
exponential back-off delays: attempt k waits ``rng.uniform(0, min(cap, base * 2**k))``.

Both depend on things tests cannot control — the wall clock and randomness — so take them as
parameters. Write tests with a ``FakeClock`` and a seeded ``random.Random``: no ``sleep``, no
flakiness, and every test finishes instantly.

Examples
--------
>>> clock = FakeClock()
>>> rl = RateLimiter(capacity=2, refill_per_sec=1.0, clock=clock)
>>> [rl.allow(), rl.allow(), rl.allow()]
[True, True, False]
>>> clock.advance(1.0); rl.allow()
True

Constraints
-----------
- capacity >= 1, refill_per_sec > 0 (ValueError otherwise).

Hints
-----
- Store the injected ``clock``; on each ``allow`` add ``elapsed * refill_per_sec`` tokens,
  capped at ``capacity``.
- ``FakeClock.advance`` moves time; tests never sleep.
- A default argument is evaluated once, at ``def`` time: patching ``time.monotonic`` later
  does not change a default that already holds the old function.

Follow-ups
----------
- Why ``time.monotonic`` and not ``time.time``? Wall-clock time can jump (NTP, DST).
- Thread safety: wrap ``allow`` in a ``threading.Lock`` if called from several threads.
- Float drift: ``t += 0.1`` ten times gives 0.9999999999999999, so a bare ``>= 1`` denies a
  request that is exactly on time (the 0.4 s demo below hits the same edge at t=2.0). Compare with a small epsilon, or count time in integer
  nanoseconds (``time.monotonic_ns``).
"""
from __future__ import annotations

import random
import time
from collections.abc import Callable

import pytest


EPS = 1e-9  # tolerance for accumulated floating-point error in token counts


class FakeClock:
    """A controllable clock: call it to read the time, ``advance`` to move it forward."""

    def __init__(self, start: float = 0.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class RateLimiter:
    def __init__(self, capacity: int, refill_per_sec: float,
                 clock: Callable[[], float] = time.monotonic) -> None:
        raise NotImplementedError("TODO")

    def _refill(self) -> None:
        raise NotImplementedError("TODO")

    def allow(self) -> bool:
        raise NotImplementedError("TODO")


def backoff_delays(attempts: int, base: float, cap: float, rng: random.Random) -> list[float]:
    raise NotImplementedError("TODO")


def solve(events: list[tuple[float, str]], capacity: int, refill: float) -> list[bool]:
    """Replay (time, 'req') events against a limiter; return the allow() results."""
    raise NotImplementedError("TODO")


# ------------------------------------------------------------------ embedded pytest suite
# TODO: write your pytest tests in this section (see the Problem); run them with
# python -m pytest exercises/<this file>  or  python exercises/<this file>


def main() -> None:
    clock = FakeClock()
    rl = RateLimiter(capacity=3, refill_per_sec=1.0, clock=clock)
    timeline = []
    for step in range(8):
        timeline.append(f"t={clock():.1f}s {'allow' if rl.allow() else 'deny '}")
        clock.advance(0.4)
    print("token bucket (capacity 3, 1 token/s), one request every 0.4 s:")
    for line in timeline:
        print("  " + line)
    print("replayed events:", solve([(0, "req"), (0, "req"), (0.5, "req"), (1.0, "req")], 2, 1.0))
    delays = backoff_delays(5, base=0.5, cap=4.0, rng=random.Random(7))
    print("backoff delays (seed 7):", [round(d, 3) for d in delays])
    print()
    from ch31_testkit import print_results, run_embedded_tests

    print_results(run_embedded_tests(__file__))


if __name__ == "__main__":
    main()
