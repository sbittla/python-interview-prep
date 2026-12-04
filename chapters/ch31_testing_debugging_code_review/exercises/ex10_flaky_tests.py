"""
Exercise 10 — Diagnosing Flaky Tests                        [Tier: ◆ Extended]
Chapter 31 · Pattern: rerun, reorder, isolate the polluter · Target time: 30 min

Problem
-------
CI fails "sometimes". The suite below (plain test functions, no pytest needed) has three
classic flakiness sources hidden in it:

- order dependence: one test leaves data in a module-level cache that another test reads;
- unseeded randomness: a test samples random numbers and checks a too-tight tolerance;
- time dependence: a test compares against "now" and fails near a boundary.

Write the diagnosis tools:

1. ``run_suite(tests, order, seed)`` — reset shared state (a fresh process), run the tests in
   ``order``, return ``{name: "pass" | "fail"}``. Each test receives an ``Env`` holding its own
   ``random.Random`` (seeded from ``seed`` and the test name) and a fixed clock, so every run is
   reproducible and a test's random numbers do not depend on which tests ran before it.
2. ``order_dependent(tests, seeds)`` — run shuffled orders (``random.Random(seed)``) and return
   the names whose outcome changes with the order.
3. ``find_polluter(tests, victim)`` — run ``[p, victim]`` for every other test ``p``; return the
   ones that make the victim fail.
4. ``failure_rate(test, runs, seed)`` — rerun one test with ``runs`` different seeded
   environments; return how many runs failed.

Then fix each test: reset state in the test (a fixture), seed the generator / test the
property with a correct tolerance, inject the clock.

Examples
--------
>>> sorted(order_dependent(SUITE, seeds=range(6)))
['test_cache_starts_empty']
>>> find_polluter(SUITE, "test_cache_starts_empty")
['test_cache_put']

Constraints
-----------
- Never "fix" flakiness with a retry decorator or a sleep: that hides real bugs.

Hints
-----
- A fresh process = clear the module-level cache before each suite run.
- Order dependence: same seeds, shuffled order; a test with two different outcomes is a victim.
- Polluter search: run ``[p, victim]`` for each other test ``p``.
- Fixed tests must pass in any order and with any seed.

Follow-ups
----------
- pytest-randomly / pytest-xdist expose order dependence; ``-p no:randomly`` to reproduce.
- Other sources: set iteration order of strings (hash randomisation, ``PYTHONHASHSEED``),
  network, shared temp files, timezones, floating-point summation order.
"""
from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta

# ------------------------------------------------------------------ code under test
_CACHE: dict[str, int] = {}


def cache_put(key: str, value: int) -> None:
    _CACHE[key] = value


def cache_size() -> int:
    return len(_CACHE)


def is_business_hours(now: datetime) -> bool:
    return now.weekday() < 5 and 9 <= now.hour < 17


@dataclass
class Env:
    """Everything nondeterministic a test may touch, injected by the runner."""
    rng: random.Random
    now: datetime = field(default_factory=lambda: datetime(2026, 3, 2, 16, 59, 30))


# ------------------------------------------------------------------ the flaky suite
def test_cache_put(env: Env) -> None:
    cache_put("a", 1)
    assert _CACHE["a"] == 1


def test_cache_starts_empty(env: Env) -> None:
    assert cache_size() == 0                         # victim: assumes nobody wrote before it


def test_mean_of_samples(env: Env) -> None:
    xs = [env.rng.random() for _ in range(50)]
    assert abs(sum(xs) / len(xs) - 0.5) < 0.03      # too tight: std error is about 0.04


def test_deadline_in_business_hours(env: Env) -> None:
    deadline = env.now + timedelta(seconds=env.rng.randint(0, 60))
    assert is_business_hours(deadline)              # fails when the deadline crosses 17:00


SUITE: dict[str, Callable[[Env], None]] = {
    f.__name__: f for f in (test_cache_put, test_cache_starts_empty, test_mean_of_samples,
                            test_deadline_in_business_hours)
}


# ------------------------------------------------------------------ diagnosis tools
def run_suite(tests: dict[str, Callable], order: list[str], seed: int = 0) -> dict[str, str]:
    raise NotImplementedError("TODO")


def order_dependent(tests: dict[str, Callable], seeds) -> set[str]:
    raise NotImplementedError("TODO")


def find_polluter(tests: dict[str, Callable], victim: str) -> list[str]:
    raise NotImplementedError("TODO")


def failure_rate(test: Callable[[Env], None], runs: int = 100, seed: int = 0) -> int:
    raise NotImplementedError("TODO")


# ------------------------------------------------------------------ the fixed tests
def test_cache_starts_empty_fixed(env: Env) -> None:
    raise NotImplementedError("TODO")


def test_mean_of_samples_fixed(env: Env) -> None:
    raise NotImplementedError("TODO")


def test_deadline_in_business_hours_fixed(env: Env) -> None:
    raise NotImplementedError("TODO")


FIXED: dict[str, Callable[[Env], None]] = {
    "test_cache_put": test_cache_put,
    "test_cache_starts_empty": test_cache_starts_empty_fixed,
    "test_mean_of_samples": test_mean_of_samples_fixed,
    "test_deadline_in_business_hours": test_deadline_in_business_hours_fixed,
}


def solve(tests: dict[str, Callable], seeds=range(6)) -> dict[str, object]:
    return {"order_dependent": sorted(order_dependent(tests, seeds)),
            "failure_rates": {n: failure_rate(t, 100) for n, t in tests.items()}}


def main() -> None:
    print("declared order:", run_suite(SUITE, list(SUITE)))
    print("reversed order:", run_suite(SUITE, list(reversed(SUITE))))
    victims = sorted(order_dependent(SUITE, range(6)))
    print("order-dependent tests:", victims)
    for v in victims:
        print(f"  polluter of {v}:", find_polluter(SUITE, v))
    print("failures in 100 seeded reruns, each test alone:")
    for name, test in SUITE.items():
        print(f"  {name:<32} {failure_rate(test, 100):>3}/100")
    print("after the fixes:")
    print("  order-dependent:", sorted(order_dependent(FIXED, range(6))))
    print("  failures:", {n: failure_rate(t, 100) for n, t in FIXED.items()})


if __name__ == "__main__":
    main()
