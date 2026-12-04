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

Approach ladder
---------------
1. Brute force — ``no_timeout``: just ``await`` the call. O(1) code, unbounded latency: one hung
   request holds its caller, its connection and (in §42.2) its semaphore slot for ever.
   Why move up: a "hang" never ends.
2. Improved   — a fixed ``wait_for`` per call (``run_steps_fixed``). Each call is bounded, but
   k sequential steps can take k · step_cap: with 3 steps, cap 2 s and an SLO of 4 s the
   worst case is 6 s. Why move up: per-call limits do not add up to an end-to-end promise.
3. Optimal    — one ``Deadline`` created at the edge and passed down; each call gets
   min(step_cap, remaining). O(1) per step; total time ≤ budget. A step started with zero
   budget left is refused instead of being sent and then cancelled.
   Hedging is a follow-up rung for tail latency: it costs up to 2× calls on slow requests.

Boundary semantics (observed on CPython 3.12/3.13, simulated and real clocks): a call whose
latency *equals* the timeout times out. Both timers fall due in the same loop iteration; the
finished call only schedules its task to resume, and the timeout's cancel runs first. Arming
order does not matter (the call also times out when its timer is armed first, and with
``asyncio.timeout()``). Treat the boundary as "too late" and test just below, at and above it.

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
    return await client.complete(prompt)


async def call_with_timeout(client: MockLLM, prompt: str, timeout: float) -> Response:
    if timeout <= 0:
        raise TimeoutError("no time left")
    try:
        return await asyncio.wait_for(client.complete(prompt), timeout)
    except asyncio.TimeoutError:
        raise TimeoutError(f"{prompt!r} timed out after {timeout:g}s") from None


class Deadline:
    def __init__(self, budget: float) -> None:
        self.expires_at = now() + budget

    def remaining(self) -> float:
        return round(self.expires_at - now(), 6)

    def timeout_for(self, step_cap: float) -> float:
        left = self.remaining()
        if left <= 0:
            raise TimeoutError("deadline exceeded")
        return min(step_cap, left)


async def run_steps_fixed(client: MockLLM, prompts: list[str], step_cap: float):
    out = []
    for p in prompts:
        try:
            await call_with_timeout(client, p, step_cap)
            out.append((p, "ok", now()))
        except TimeoutError:
            out.append((p, "timeout", now()))
    return out


async def run_steps(client: MockLLM, prompts: list[str], budget: float, step_cap: float):
    deadline, out, failed = Deadline(budget), [], False
    for p in prompts:
        if failed:
            out.append((p, "skipped", now()))
            continue
        try:
            await call_with_timeout(client, p, deadline.timeout_for(step_cap))
            out.append((p, "ok", now()))
        except TimeoutError:
            out.append((p, "timeout", now()))
            failed = True
    return out


async def hedged(primary: MockLLM, backup: MockLLM, prompt: str,
                 hedge_after: float) -> tuple[str, Response]:
    first = asyncio.ensure_future(primary.complete(prompt))
    tasks = {first: primary.name}
    done, _ = await asyncio.wait({first}, timeout=hedge_after)
    if not done:
        tasks[asyncio.ensure_future(backup.complete(prompt))] = backup.name
    pending = set(tasks)
    try:
        while pending:
            done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
            for t in sorted(done, key=lambda t: tasks[t]):
                if t.exception() is None:
                    return tasks[t], t.result()
        raise next(iter(tasks)).exception()          # every call failed: re-raise the first
    finally:
        for t in pending:
            t.cancel()
        await asyncio.gather(*pending, return_exceptions=True)   # let cancellation finish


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
