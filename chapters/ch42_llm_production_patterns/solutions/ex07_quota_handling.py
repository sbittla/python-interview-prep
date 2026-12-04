"""
Exercise 07 — API Quota Handling: Requests- and Tokens-per-Minute     [Tier: ★ Core]
Chapter 42 · Pattern: async dual token bucket with reservations · Target time: 35 min

Problem
-------
A provider allows ``rpm`` requests and ``tpm`` tokens per minute. Write ``TokenQuota(rpm, tpm)``:

- Two token buckets (→ §29.5), full at start, refilled continuously at ``rpm/60`` and
  ``tpm/60`` per second, never above their capacity.
- ``await acquire(tokens)`` waits (on the simulated clock) until one request **and** ``tokens``
  tokens are available, takes them, and returns the admission time. Waiters are served in
  arrival order (FIFO). A request needing more than ``tpm`` tokens can never fit: raise
  ``ValueError`` at once instead of waiting for ever.
- ``settle(reserved, actual)``: you reserve an *estimate* (prompt + ``max_tokens``) before the
  call; afterwards, refund the unused part or charge the overage (the level may go negative).
- ``pause(seconds)``: a 429 with ``Retry-After`` pauses **every** caller sharing the quota.

Examples
--------
>>> q = TokenQuota(rpm=60, tpm=600)                  # 10 tokens/s
>>> run(admit_all(q, [300, 300, 200, 50]))
[0.0, 0.0, 20.0, 25.0]

Constraints
-----------
- ``rpm, tpm > 0``; ``0 < tokens``. Times are simulated; refills are computed lazily.

Approach ladder
---------------
1. Brute force — no client-side quota: send everything and retry on 429. Every rejected call
   costs a round trip, and all workers retry together. Why move up: the provider's limit is
   known, so most 429s are avoidable.
2. Improved   — a requests-per-minute limiter only. O(1) per request, but the example's four requests
   (850 tokens) pass a 60 RPM check while breaking a 600 TPM limit. Why move up: LLM quotas are in tokens.
3. Optimal    — dual bucket (requests and tokens) with reservations, ``settle`` and a shared
   ``pause``. O(1) per acquire plus the wait; memory O(1) per quota (per key or tenant).

Follow-ups
----------
- Head-of-line blocking: FIFO makes a small request wait behind a big one; a scheduler can
  let small ones pass, at the risk of starving big ones.
- Several processes share one provider key: the bucket must live in a shared store with an
  atomic check-and-take (→ §29.5 follow-ups).
- Per-tenant quotas in front of the provider quota (→ §43.3).

Wrong-but-tempting
------------------
- Charging only the prompt tokens: output tokens count against TPM too.
- Waiting for a request larger than the bucket: it never fits; reject it (or split it).
- Pausing only the worker that got the 429: the others keep hitting the limit.
- Refilling with ``time.time()`` inside the bucket: untestable and not virtual-clock friendly.
"""
from __future__ import annotations

import asyncio

from simclock import now, run

_EPS = 1e-9


class TokenQuota:
    def __init__(self, rpm: float, tpm: float) -> None:
        if rpm <= 0 or tpm <= 0:
            raise ValueError("rpm and tpm must be positive")
        self.cap = {"req": float(rpm), "tok": float(tpm)}
        self.rate = {k: v / 60.0 for k, v in self.cap.items()}
        self.level = dict(self.cap)
        self.last: float | None = None
        self.blocked_until = 0.0
        self._lock: asyncio.Lock | None = None

    def _refill(self) -> None:
        t = now()
        if self.last is not None:
            for k in self.level:
                self.level[k] = min(self.cap[k], self.level[k] + (t - self.last) * self.rate[k])
        self.last = t

    def _wait_needed(self, tokens: float) -> float:
        need = {"req": 1.0, "tok": float(tokens)}
        waits = [(need[k] - self.level[k]) / self.rate[k] for k in need
                 if self.level[k] < need[k] - _EPS]
        return max([self.blocked_until - now(), 0.0, *waits])

    async def acquire(self, tokens: float) -> float:
        if tokens > self.cap["tok"]:
            raise ValueError(f"{tokens} tokens can never fit a {self.cap['tok']:g}-token bucket")
        if self._lock is None:
            self._lock = asyncio.Lock()              # FIFO: waiters queue in arrival order
        async with self._lock:
            while True:
                self._refill()
                wait = self._wait_needed(tokens)
                if wait <= _EPS:
                    self.level["req"] -= 1
                    self.level["tok"] -= tokens
                    return now()
                await asyncio.sleep(wait)

    def settle(self, reserved: float, actual: float) -> None:
        self._refill()
        self.level["tok"] = min(self.cap["tok"], self.level["tok"] + reserved - actual)

    def pause(self, seconds: float) -> None:
        self.blocked_until = max(self.blocked_until, now() + seconds)


async def admit_all(quota: TokenQuota, sizes: list[float]) -> list[float]:
    """Start one task per request at t=0 (in list order); return admission times."""
    return list(await asyncio.gather(*(quota.acquire(s) for s in sizes)))


def rpm_only_overshoot(sizes: list[float], rpm: int, tpm: int) -> int:
    """Rung 2: tokens an RPM-only limiter sends in the first minute beyond the TPM limit."""
    return max(0, sum(sizes[:rpm]) - tpm)


def main() -> None:
    sizes = [300, 300, 200, 50]
    print("rpm=60 tpm=600, sizes", sizes, "-> admitted at", run(admit_all(TokenQuota(60, 600), sizes)))
    print("RPM-only limiter sends", rpm_only_overshoot(sizes, 60, 600), "tokens over the TPM limit")
    print("rpm=2 (one request per 30 s):", run(admit_all(TokenQuota(2, 6000), [10, 10, 10])))

    async def with_refund():
        q, times = TokenQuota(60, 600), []
        times.append(await q.acquire(500))          # reserve prompt + max_tokens
        q.settle(reserved=500, actual=120)          # the reply was short: refund 380
        times.append(await q.acquire(400))
        return times, round(q.level["tok"], 6)
    print("reserve 500, actual 120, then 400:", run(with_refund()))

    async def shared_pause():
        q = TokenQuota(600, 60000)
        await q.acquire(10)
        q.pause(4.0)                                # one worker saw 429, Retry-After: 4
        return await admit_all(q, [10, 10])
    print("after a 429 with Retry-After 4, both workers wait:", run(shared_pause()))

    async def too_big():
        try:
            await TokenQuota(60, 600).acquire(601)
        except ValueError as exc:
            return f"rejected at t={now():g}: {exc}"
    print(run(too_big()))


if __name__ == "__main__":
    main()
