"""
Exercise 02 — Bounded Fan-out with Semaphore and return_exceptions   [Tier: ★ Core]
Chapter 42 · Pattern: semaphore per task + gather(return_exceptions=True) · Target time: 20 min

Problem
-------
Send n prompts to an LLM API that allows at most ``limit`` concurrent requests.

1. ``fan_out(client, prompts, limit)`` returns one entry per prompt, **in input order**: the
   ``Response``, or the exception that call raised. One failure must not lose the other results.
2. ``summarize(results)`` returns ``{"ok": k, "<ErrorType>": m, ...}`` with sorted keys.

Examples
--------
>>> client = MockLLM(by_prompt={"p2": ["400"]})
>>> results = run(fan_out(client, ["p0", "p1", "p2", "p3"], limit=2))
>>> summarize(results), client.peak
({'BadRequestError': 1, 'ok': 3}, 2)

Constraints
-----------
- ``limit >= 1`` (else ``ValueError``); ``prompts`` may be empty.
- Treat any ``BaseException`` in the results as a failure: with ``return_exceptions=True`` a
  cancelled child shows up as a ``CancelledError`` *instance*, which is not an ``Exception``.

Hints
-----
- Create the semaphore inside the coroutine (inside the running loop).
- Acquire it inside each per-prompt task, not around the ``gather``.
- ``gather`` keeps input order; ``return_exceptions=True`` turns failures into values.

Follow-ups
----------
- For n in the millions, keep ``limit`` worker tasks pulling from a queue (O(limit) tasks,
  → §28.10) instead of creating n tasks up front.
- ``TaskGroup`` (3.11+) is the opposite policy: the first failure cancels the siblings.
- Requests-per-minute and tokens-per-minute limits need a quota, not just a semaphore (§42.7).

Wrong-but-tempting
------------------
- ``async with sem: await gather(...)`` around the whole gather: one acquisition, no limit.
- Filtering failures with ``isinstance(r, Exception)``: misses ``CancelledError``.
- Assuming plain ``gather`` cancels the other calls when one fails: it does not.
"""
from __future__ import annotations

import asyncio
from collections import Counter

from mockllm import BadRequestError, MockLLM, Response
from simclock import now, run


async def sequential(client: MockLLM, prompts: list[str]) -> list[Response]:
    raise NotImplementedError("TODO")


async def gather_all(client: MockLLM, prompts: list[str]) -> list[Response]:
    raise NotImplementedError("TODO")


async def fan_out(client: MockLLM, prompts: list[str], limit: int) -> list:
    raise NotImplementedError("TODO")


def summarize(results: list) -> dict[str, int]:
    raise NotImplementedError("TODO")


def main() -> None:
    prompts = [f"p{i}" for i in range(6)]

    async def timed(make):
        client = MockLLM(by_prompt={"p3": ["400"]})
        try:
            res = summarize(await make(client))
        except BadRequestError:
            res = f"raised BadRequestError at t={now():g} while {client.in_flight} calls still ran"
        return f"t={now():g} peak={client.peak} -> {res}"

    print("sequential   :", run(timed(lambda c: sequential(c, prompts[:3]))), "(first 3 only)")
    print("gather_all   :", run(timed(lambda c: gather_all(c, prompts))))
    for limit in (1, 2, 4, 10):
        print(f"fan_out k={limit:<2}:", run(timed(lambda c, k=limit: fan_out(c, prompts, k))))

    everyone_fails = MockLLM(default="503")
    print("\nall failing  :", summarize(run(fan_out(everyone_fails, prompts, 3))))
    print("empty input  :", run(fan_out(MockLLM(), [], 3)))

    async def cancelled_child():
        async def victim():
            await asyncio.sleep(10)
        t = asyncio.ensure_future(victim())
        asyncio.get_running_loop().call_later(1, t.cancel)
        res = await asyncio.gather(t, asyncio.sleep(2, "done"), return_exceptions=True)
        return [type(r).__name__ if isinstance(r, BaseException) else r for r in res]
    print("cancelled child is a result:", run(cancelled_child()))


if __name__ == "__main__":
    main()
