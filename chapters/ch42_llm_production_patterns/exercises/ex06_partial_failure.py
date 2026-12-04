"""
Exercise 06 — Partial-Failure Handling: a Resilient Batch Client      [Tier: ★ Core]
Chapter 42 · Pattern: timeout + retry with jitter + semaphore + fallback, per item · Target time: 40 min

Problem
-------
Summarise n document chunks with an unreliable LLM. Write
``process_batch(primary, prompts, *, limit, timeout, attempts, base, cap, rng, fallback=None,
min_ok=1.0)`` returning a ``Report``:

- ``items``: one ``Item(index, status, text, attempts, error)`` per prompt, in input order;
  ``status`` is ``"ok"``, ``"fallback"`` (the primary gave up, ``fallback`` answered) or
  ``"failed"``.
- Each attempt is limited to ``timeout``; retryable errors (``ServerError``, ``RateLimitError``,
  timeouts) are retried up to ``attempts`` times with full-jitter backoff (→ ex03), but a
  ``BadRequestError`` is final at once. At most ``limit`` calls are in flight, and a task
  **does not hold its slot while it sleeps** between attempts.
- ``coverage`` = answered (ok + fallback) / n; ``degraded`` = coverage < ``min_ok`` or any
  fallback was used. ``retry_failed(report, ...)`` re-runs only the items that failed with a
  retryable error. (``Retry-After`` handling, shown in ex03, is left out here for brevity.)

Examples
--------
>>> rep = run(process_batch(MockLLM(by_prompt={"c1": ["503", "ok"], "c2": ["400"]}),
...                         ["c0", "c1", "c2"], limit=2, timeout=2, attempts=3, base=0.5,
...                         cap=4, rng=random.Random(0)))
>>> [i.status for i in rep.items], rep.coverage
(['ok', 'ok', 'failed'], 0.667)

Constraints
-----------
- n may be 0 (coverage 1.0); ``limit >= 1``; ``attempts >= 1``.

Hints
-----
- Hold the semaphore only around one attempt (a small ``attempt`` helper), never during sleeps.
- Per item: loop over attempts; return early on success or ``BadRequestError``; fall back last.
- Coverage counts ok + fallback; ``retry_failed`` passes ``indices`` of retryable failures only.

Follow-ups
----------
- Deadline for the whole batch (ex01) instead of per-item limits only.
- For map-reduce summaries, say which chunks are missing ("covers 9 of 10 sections").
- Persist per-item status so a crashed job resumes without paying for done items again.

Wrong-but-tempting
------------------
- Holding the semaphore during backoff sleeps: sleeping tasks starve the working ones.
- Silently dropping failed items: the answer looks complete but is not.
- Retrying a ``BadRequestError`` or falling back on it: the fallback gets the same bad input.
- Mixing fallback answers into results without marking them.
"""
from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass

from mockllm import BadRequestError, LLMError, MockLLM
from simclock import now, run


@dataclass
class Item:
    index: int
    status: str
    text: str | None
    attempts: int
    error: str | None = None


@dataclass
class Report:
    items: list[Item]
    coverage: float
    degraded: bool


async def all_or_nothing(client: MockLLM, prompts: list[str]) -> list[str]:
    raise NotImplementedError("TODO")


async def process_batch(primary: MockLLM, prompts: list[str], *, limit: int, timeout: float,
                        attempts: int, base: float, cap: float, rng: random.Random,
                        fallback: MockLLM | None = None, min_ok: float = 1.0,
                        indices: list[int] | None = None) -> Report:
    raise NotImplementedError("TODO")


async def retry_failed(report: Report, primary: MockLLM, prompts: list[str], **kw) -> Report:
    raise NotImplementedError("TODO")


def main() -> None:
    prompts = [f"c{i}" for i in range(6)]
    scripts = {"c1": ["503", "ok"], "c2": ["hang", "503", "ok"], "c3": ["400"],
               "c4": ["503", "503", "503"], "c5": ["429:1", "ok"]}
    kw = dict(limit=2, timeout=2.0, attempts=3, base=0.5, cap=4.0)

    async def gather_only():
        try:
            return await all_or_nothing(MockLLM(by_prompt=scripts), prompts)
        except LLMError as exc:
            return f"{type(exc).__name__}: all 6 answers lost"
    print("rung 1 gather      :", run(gather_only()))

    async def full():
        primary = MockLLM(by_prompt=scripts)
        rep = await process_batch(primary, prompts, rng=random.Random(3),
                                  fallback=MockLLM(name="mock-small"), **kw)
        return rep, now(), primary.peak, primary.calls()
    rep, t, peak, calls = run(full())
    print(f"rung 3 + fallback  : t={t:g} peak={peak} primary calls={calls} "
          f"coverage={rep.coverage} degraded={rep.degraded}")
    for it in rep.items:
        print(f"  {it}")

    async def two_passes():
        primary = MockLLM(by_prompt={"c1": ["503", "503", "ok"], "c3": ["400"]})
        rep1 = await process_batch(primary, prompts, rng=random.Random(3), **{**kw, "attempts": 2})
        rep2 = await retry_failed(rep1, primary, prompts, rng=random.Random(4),
                                  **{**kw, "attempts": 2})
        return rep1, rep2
    rep1, rep2 = run(two_passes())
    print("pass 1:", [it.status for it in rep1.items], rep1.coverage)
    print("retry failed only:", [(it.index, it.status, it.error) for it in rep2.items
                                 if it.index in (1, 3)],
          rep2.coverage)


if __name__ == "__main__":
    main()
