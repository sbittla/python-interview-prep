"""
Exercise 01 — Timeouts, Deadlines and Cancellation for LLM Calls   [Tier: ★ Core]
Chapter 42 · Pattern: per-call timeout + propagated deadline + cancel the loser · Target time: 25 min

Problem
-------
An LLM call can take 0.5 s or never return. Write:

1. ``call_with_timeout(client, prompt, timeout)``: return the response, or raise
   ``TimeoutError`` once ``timeout`` simulated seconds pass (the call is cancelled).
2. ``Deadline(budget)``: ``remaining()`` and ``timeout_for(step_cap)`` = min(step_cap,
   remaining); raise ``TimeoutError`` *without calling* when nothing remains.
3. ``run_steps(client, prompts, budget, step_cap)``: call the prompts one after another under a
   single end-to-end deadline; return ``[(prompt, "ok"|"timeout"|"skipped", t_end)]``. After the
   first timeout the remaining steps are ``"skipped"``.
4. ``hedged(primary, backup, prompt, hedge_after)``: start ``primary``; if it has not answered
   after ``hedge_after`` s, also start ``backup``; return ``(winner_name, response)`` from
   the first success and cancel the other call (and wait for that cancellation to finish).

Examples
--------
>>> run(call_with_timeout(MockLLM(latency=1.0), "q", 2.0)).text
'answer(q)'
>>> run(call_with_timeout(MockLLM(latency=2.0), "q", 2.0))    # exactly at the boundary
Traceback (most recent call last):
TimeoutError

Constraints
-----------
- ``timeout > 0``; times are simulated (``simclock``), so outputs are exact.
- Python 3.10 compatible: use ``asyncio.wait_for`` and catch ``asyncio.TimeoutError`` (an alias
  of the builtin ``TimeoutError`` only from 3.11).

Hints
-----
- Wrap the call in ``asyncio.wait_for``; convert ``asyncio.TimeoutError`` to ``TimeoutError``.
- ``Deadline`` stores ``expires_at = now() + budget``; every step asks it for
  ``min(step_cap, remaining)`` and refuses when nothing is left.
- Hedging: ``asyncio.wait(..., timeout=hedge_after)``, then ``FIRST_COMPLETED``; in ``finally``
  cancel what is pending and ``gather(..., return_exceptions=True)`` it.

Follow-ups
----------
- ``asyncio.timeout()`` (3.11+) puts one deadline over a block of awaits (→ §28.7).
- Propagate the deadline to the server (a request header) so it can stop work you no longer want.
- Hedge only idempotent calls (§42.3) and only after the p95 latency, or cost explodes.

Wrong-but-tempting
------------------
- ``except Exception`` around the call to "handle" cancellation: ``CancelledError`` is a
  ``BaseException``; swallowing it breaks timeouts and shutdown.
- Restarting the full ``step_cap`` for every step (the rung-2 bug).
- ``task.cancel()`` without awaiting the task: the cancellation has not happened yet when
  you return, and its exception is never retrieved.
"""
from __future__ import annotations

import asyncio

from mockllm import MockLLM, Response
from simclock import now, run


async def no_timeout(client: MockLLM, prompt: str) -> Response:
    raise NotImplementedError("TODO")


async def call_with_timeout(client: MockLLM, prompt: str, timeout: float) -> Response:
    raise NotImplementedError("TODO")


class Deadline:
    def __init__(self, budget: float) -> None:
        self.expires_at = now() + budget

    def remaining(self) -> float:
        raise NotImplementedError("TODO")

    def timeout_for(self, step_cap: float) -> float:
        raise NotImplementedError("TODO")


async def run_steps_fixed(client: MockLLM, prompts: list[str], step_cap: float):
    raise NotImplementedError("TODO")


async def run_steps(client: MockLLM, prompts: list[str], budget: float, step_cap: float):
    raise NotImplementedError("TODO")


async def hedged(primary: MockLLM, backup: MockLLM, prompt: str,
                 hedge_after: float) -> tuple[str, Response]:
    raise NotImplementedError("TODO")


def main() -> None:
    for latency in (1.999, 2.0, 2.001):
        async def probe(lat=latency):
            try:
                await call_with_timeout(MockLLM(latency=lat), "q", 2.0)
                return f"ok at t={now():g}"
            except TimeoutError:
                return f"timeout at t={now():g}"
        print(f"latency {latency:<5} timeout 2.0 -> {run(probe())}")

    print("\nhang + timeout 1.5:", end=" ")
    client = MockLLM(["hang"])

    async def hang():
        try:
            await call_with_timeout(client, "q", 1.5)
        except TimeoutError:
            return now()
    print(f"t={run(hang()):g} log={client.log}")

    steps = ["rewrite", "answer", "check"]
    script = ["ok:1.5", "ok:1.9", "ok:1.9"]
    print("\nfixed 2 s per step :", run(run_steps_fixed(MockLLM(script), steps, 2.0)))
    print("deadline 4 s, cap 2:", run(run_steps(MockLLM(script), steps, 4.0, 2.0)))

    primary, backup = MockLLM(["ok:5.0"], name="primary"), MockLLM(["ok:1.0"], name="backup")

    async def hedge():
        name, resp = await hedged(primary, backup, "q", hedge_after=0.8)
        return name, resp.text, now()
    print("\nhedged:", run(hedge()), "primary log:", [e for _, _, e in primary.log])


if __name__ == "__main__":
    main()
