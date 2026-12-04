"""
Exercise 03 — Exponential Backoff with Jitter, Retry-After and Idempotency   [Tier: ★ Core]
Chapter 42 · Pattern: capped backoff + jitter + idempotency key · Target time: 30 min

Problem
-------
1. Delay functions for retry number ``k`` (0-based), with ``ceiling = min(cap, base * 2**k)``:
   ``no_jitter`` = ceiling; ``full_jitter`` = uniform(0, ceiling);
   ``equal_jitter`` = ceiling/2 + uniform(0, ceiling/2);
   ``decorrelated_jitter(prev, base, cap, rng)`` = min(cap, uniform(base, 3 * prev)).
2. ``retry_call(client, prompt, *, max_attempts, base, cap, rng, timeout, idempotency_key=None)``:
   retry only retryable failures (``ServerError``, ``RateLimitError``, timeouts); raise a
   ``BadRequestError`` at once. Before retry k sleep ``full_jitter(k)``, but never less than a
   429's ``retry_after``. Never sleep after the last attempt. Return ``(response, log)``; after
   ``max_attempts`` failures raise ``RetryError`` carrying ``log`` and ``last`` (the last error).
   The same ``idempotency_key`` is sent on every attempt.
3. ``herd(n, kind, rng)``: n clients that all failed at t = 0 compute their first retry delay;
   return the largest number that land in the same 100 ms bucket.

Examples
--------
>>> rng = random.Random(0)
>>> round(full_jitter(3, 0.5, 10, rng), 4)     # uniform(0, min(10, 0.5 * 8))
3.3777

Constraints
-----------
- ``max_attempts >= 1``; ``0 < base <= cap``. All randomness comes from the injected ``rng``.

Approach ladder
---------------
1. Brute force — retry immediately in a loop: O(attempts) calls in ≈ 0 s; during an overload
   every client multiplies the load (a retry storm). Why move up: retries must slow down.
2. Improved   — exponential backoff without jitter: wait base · 2^k, capped. Clients that failed
   together retry together: ``herd`` puts all 100 in one bucket. Why move up: synchronised
   waves re-create the overload at every step.
3. Optimal    — capped backoff with full jitter (spreads the herd: max 16 of 100 per 100 ms bucket in
   the demo), honour ``Retry-After``, retry only retryable errors, and reuse one idempotency key
   so a retried request whose reply was lost is not executed twice. O(attempts) time and log;
   worst case Σ attempts·timeout + Σ_k min(cap, base·2^k) simulated seconds.

Follow-ups
----------
- A retry budget (e.g. retries ≤ 10 % of requests) bounds amplification across the fleet.
- Combine with a circuit breaker (§42.4) so a dead backend is not retried at all.
- Idempotency keys need server-side storage with a TTL and must be scoped per caller.

Wrong-but-tempting
------------------
- Generating a fresh key on every attempt (``uuid4()`` inside the loop): no deduplication.
- Retrying a 400 or a content-policy refusal: same input, same failure, more cost.
- Sleeping after the final attempt; ignoring ``Retry-After``; ``except Exception`` that also
  catches programming errors (``KeyError``) and retries them.
"""
from __future__ import annotations

import asyncio
import random
from collections import Counter

from mockllm import BadRequestError, LLMError, MockLLM, RateLimitError, Response, ServerError
from simclock import now, run


class RetryError(Exception):
    def __init__(self, log: list[str], last: BaseException) -> None:
        super().__init__(f"gave up after {len(log)} attempts: {last!r}")
        self.log, self.last = log, last


def _ceiling(k: int, base: float, cap: float) -> float:
    return min(cap, base * 2 ** k)


def no_jitter(k: int, base: float, cap: float, rng: random.Random | None = None) -> float:
    return _ceiling(k, base, cap)


def full_jitter(k: int, base: float, cap: float, rng: random.Random) -> float:
    return rng.uniform(0, _ceiling(k, base, cap))


def equal_jitter(k: int, base: float, cap: float, rng: random.Random) -> float:
    half = _ceiling(k, base, cap) / 2
    return half + rng.uniform(0, half)


def decorrelated_jitter(prev: float, base: float, cap: float, rng: random.Random) -> float:
    return min(cap, rng.uniform(base, 3 * prev))


async def retry_call(client: MockLLM, prompt: str, *, max_attempts: int, base: float, cap: float,
                     rng: random.Random, timeout: float,
                     idempotency_key: str | None = None) -> tuple[Response, list[str]]:
    log: list[str] = []
    for attempt in range(max_attempts):
        try:
            resp = await asyncio.wait_for(
                client.complete(prompt, idempotency_key=idempotency_key), timeout)
            log.append(f"t={now():g} attempt {attempt + 1}: ok")
            return resp, log
        except BadRequestError:
            raise                                          # not retryable: fail fast
        except (LLMError, asyncio.TimeoutError) as exc:
            last = exc
            log.append(f"t={now():g} attempt {attempt + 1}: {type(exc).__name__}")
        if attempt + 1 < max_attempts:                     # no sleep after the last attempt
            delay = full_jitter(attempt, base, cap, rng)
            if isinstance(last, RateLimitError):
                delay = max(delay, last.retry_after)
            await asyncio.sleep(delay)
    raise RetryError(log, last)


def herd(n: int, kind: str, rng: random.Random, base: float = 1.0, cap: float = 8.0) -> int:
    fn = {"none": no_jitter, "full": full_jitter, "equal": equal_jitter}[kind]
    buckets = Counter(int(fn(0, base, cap, rng) * 10) for _ in range(n))   # 100 ms buckets
    return max(buckets.values())


def main() -> None:
    rng = random.Random(42)
    print("retry k :", "  ".join(f"{k:>5}" for k in range(6)))
    print("ceiling :", "  ".join(f"{no_jitter(k, 0.5, 8):5.2f}" for k in range(6)))
    print("full    :", "  ".join(f"{full_jitter(k, 0.5, 8, rng):5.2f}" for k in range(6)))
    print("equal   :", "  ".join(f"{equal_jitter(k, 0.5, 8, rng):5.2f}" for k in range(6)))
    prev, decor = 0.5, []
    for _ in range(6):
        prev = decorrelated_jitter(prev, 0.5, 8, rng)
        decor.append(prev)
    print("decorr  :", "  ".join(f"{d:5.2f}" for d in decor))

    for kind in ("none", "equal", "full"):
        print(f"herd of 100, {kind:<5} jitter: max {herd(100, kind, random.Random(1))} "
              "clients in one 100 ms bucket")

    def attempt(script, **kw):
        client = MockLLM(script)
        try:
            resp, log = run(retry_call(client, "q", rng=random.Random(7), timeout=2.0, **kw))
            return log
        except (RetryError, BadRequestError) as exc:
            return f"{type(exc).__name__}: {getattr(exc, 'log', '')}"

    common = dict(max_attempts=4, base=0.5, cap=8.0)
    print("\n503, 503, ok      :", attempt(["503", "503", "ok"], **common))
    print("429 retry-after 3 :", attempt(["429:3", "ok"], **common))
    print("hang, ok          :", attempt(["hang", "ok"], **common))
    print("400               :", attempt(["400", "ok"], **common))
    print("always 503        :", attempt(["503"] * 9, **common))

    for key in (None, "req-17"):
        client = MockLLM(["lost", "ok"])
        resp, log = run(retry_call(client, "charge card", rng=random.Random(7), timeout=2.0,
                                   idempotency_key=key, **common))
        print(f"\nkey={key}: executions on server = {client.executions}, "
              f"events = {[e for _, _, e in client.log]}")


if __name__ == "__main__":
    main()
