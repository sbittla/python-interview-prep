"""
Exercise 04 — Circuit Breaker with Half-Open Probes                 [Tier: ★ Core]
Chapter 42 · Pattern: three-state machine on an injected clock · Target time: 30 min

Problem
-------
Implement ``CircuitBreaker(failure_threshold, cooldown, clock, half_open_max=1)``:

- **closed**: calls pass. A failure increments a counter of *consecutive* failures; a success
  resets it. Reaching ``failure_threshold`` opens the circuit at ``opened_at = clock()``.
- **open**: calls fail fast with ``CircuitOpenError`` (the backend is not called). Once
  ``clock() - opened_at >= cooldown`` the state reads as **half_open**.
- **half_open**: at most ``half_open_max`` probe calls may be in flight; extra callers fail fast.
  A probe success closes the circuit (counter 0); a probe failure re-opens it with a fresh
  ``opened_at``.
- Only failures of the types in ``trip_on`` count (default: ``ServerError``, timeouts). Other
  exceptions (``BadRequestError``: the caller's bug) pass through and count as neither success
  nor failure.
- ``transitions`` records ``(time, old, new)``.

``async call(fn, *args, **kwargs)`` wraps one awaitable call.

Examples
--------
>>> t = 0.0
>>> cb = CircuitBreaker(2, cooldown=5, clock=lambda: t)
>>> cb.on_failure(); cb.on_failure(); cb.state
'open'
>>> t = 5.0; cb.state                          # exactly at the cooldown boundary
'half_open'

Constraints
-----------
- ``failure_threshold >= 1``, ``cooldown > 0``. The clock is injected (tests never sleep).

Hints
-----
- Compute "open → half_open" lazily in the ``state`` property: ``clock() - opened_at >= cooldown``.
- Half-open: count probes in flight; a probe failure re-opens with a fresh ``opened_at``.
- In ``call``, catch ``trip_on`` separately from everything else (``on_ignored`` frees a probe).

Follow-ups
----------
- Error *rate* over a sliding window (e.g. ≥ 50 % of the last 20 calls) instead of a
  consecutive count, so one success amid many failures does not hide an outage.
- One breaker per backend (and per region/model), not one global breaker.
- Serve a fallback (smaller model, cached answer) while open, and log that quality dropped.

Wrong-but-tempting
------------------
- Counting a 400 as a backend failure: one buggy client opens the circuit for everybody.
- Letting every caller probe in half-open: the recovering backend gets the whole herd.
- Using ``>`` instead of ``>=`` for the cooldown, or not restarting the cooldown after a failed
  probe (the breaker then flaps between open and half-open on every call).
"""
from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable

from mockllm import BadRequestError, MockLLM, ServerError
from simclock import now, run


class CircuitOpenError(Exception):
    pass


class CircuitBreaker:
    def __init__(self, failure_threshold: int, cooldown: float, clock: Callable[[], float],
                 half_open_max: int = 1,
                 trip_on: tuple[type[BaseException], ...] = (ServerError, asyncio.TimeoutError)):
        if failure_threshold < 1 or cooldown <= 0:
            raise ValueError("need failure_threshold >= 1 and cooldown > 0")
        self.threshold, self.cooldown, self.clock = failure_threshold, cooldown, clock
        self.half_open_max, self.trip_on = half_open_max, trip_on
        self._state, self.failures, self.opened_at, self.probes = "closed", 0, 0.0, 0
        self.transitions: list[tuple[float, str, str]] = []

    def _move(self, new: str) -> None:
        self.transitions.append((self.clock(), self._state, new))
        self._state = new

    @property
    def state(self) -> str:
        raise NotImplementedError("TODO")

    def before_call(self) -> None:
        raise NotImplementedError("TODO")

    def on_success(self) -> None:
        raise NotImplementedError("TODO")

    def on_failure(self) -> None:
        raise NotImplementedError("TODO")

    def on_ignored(self) -> None:
        raise NotImplementedError("TODO")

    async def call(self, fn: Callable[..., Awaitable[Any]], *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError("TODO")


def main() -> None:
    async def traffic(use_breaker: bool):
        backend = MockLLM(latency=0.5, outages=[(2.0, 10.0)])
        cb = CircuitBreaker(3, cooldown=3.0, clock=now)
        line = []
        for second in range(14):
            await asyncio.sleep(second - now())       # one request per simulated second
            try:
                if use_breaker:
                    await cb.call(backend.complete, f"r{second}")
                else:
                    await backend.complete(f"r{second}")
                line.append("ok")
            except CircuitOpenError:
                line.append("fast")
            except ServerError:
                line.append("503")
        return line, backend.calls("ServerError"), cb.transitions

    for use in (False, True):
        line, doomed, transitions = run(traffic(use))
        print(f"breaker={use!s:<5} doomed backend calls={doomed}  " + " ".join(line))
    print("transitions:", [(t, a, b) for t, a, b in transitions])

    t = 0.0
    cb = CircuitBreaker(1, cooldown=5.0, clock=lambda: t)
    cb.on_failure()
    t = 4.999999
    before = cb.state
    t = 5.0
    print(f"\ncooldown boundary: t=4.999999 -> {before}, t=5.0 -> {cb.state}")
    cb.before_call()                                   # first caller becomes the probe
    try:
        cb.before_call()
    except CircuitOpenError as exc:
        print("second caller while probing:", exc)
    cb.on_failure()
    print("probe failed ->", cb.state, "opened_at =", cb.opened_at)

    async def bad_request_does_not_trip():
        cb2 = CircuitBreaker(1, 5.0, clock=now)
        try:
            await cb2.call(MockLLM(["400"]).complete, "x")
        except BadRequestError:
            pass
        return cb2.state
    print("400 through breaker ->", run(bad_request_does_not_trip()))


if __name__ == "__main__":
    main()
