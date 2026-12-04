"""
Exercise 08 — Caching LLM Calls: TTL, Single-Flight, Semantic Cache   [Tier: ★ Core]
Chapter 42 · Pattern: TTL + LRU cache, request coalescing, similarity lookup · Target time: 35 min

Problem
-------
1. ``TTLCache(ttl, max_entries, clock)``: ``get(key)`` returns the value or ``None``; an entry
   set at time s is valid while ``clock() < s + ttl`` (it is **expired at exactly s + ttl**).
   Over ``max_entries``, evict the least recently used entry (→ §29.2). Count hits and misses.
2. ``cache_key(tenant, model, prompt, params)``: a deterministic key over everything that
   changes the answer (tenant, model, whitespace-normalised prompt, sorted params). Return
   ``None`` (do not cache) when ``temperature > 0``: the caller asked for varied answers.
3. ``CachedClient(client, cache)``: ``await complete(tenant, prompt, **params)`` serves from the
   cache, and **coalesces** concurrent identical misses into one backend call (single-flight).
   Errors are not cached: every waiter gets the exception, and the next call tries again.
4. ``SemanticCache(threshold)``: ``put(tenant, query, answer)`` / ``get(tenant, query)``: return
   the stored answer whose query has cosine similarity ≥ ``threshold`` (bag-of-words vectors
   here; an embedding model in production), only within the same tenant, else ``None``.

Examples
--------
>>> t = 0.0; c = TTLCache(ttl=10, max_entries=2, clock=lambda: t)
>>> c.set("k", "v"); t = 9.999; c.get("k")
'v'
>>> t = 10.0; c.get("k") is None
True

Constraints
-----------
- ``ttl > 0``, ``max_entries >= 1``. Clock injected; no real sleeps.

Approach ladder
---------------
1. Brute force — no cache: every repeat pays full latency and tokens. Why move up: repeated
   prompts (system prompts, popular questions, retries) are common.
2. Improved   — exact-match dict: O(1) lookups, but unbounded memory, stale answers for ever,
   and a key on the prompt alone leaks one tenant's answer to another. Concurrent identical
   misses each pay for a call (the "thundering herd" on a cold key).
   Why move up: memory, freshness and isolation.
3. Optimal    — TTL + LRU (O(1) get/set via ``OrderedDict``), a full key, single-flight
   (n concurrent misses → 1 call). Then, optionally, a semantic layer: O(m·d) per lookup over m
   stored queries (an ANN index in production, → §40.7) that answers paraphrases, at the risk of
   **false hits**: near-identical wording can need a different answer.

Follow-ups
----------
- Provider-side prompt (prefix) caching is different: it reuses the KV cache of a repeated
  prompt prefix, lowering cost and time-to-first-token, but still generates a fresh answer.
- Invalidate on model, prompt-template or index version change: put the version in the key.
- Measure semantic-cache precision on labelled query pairs before choosing a threshold.

Wrong-but-tempting
------------------
- ``now > expires_at`` (serves an entry at exactly its expiry time).
- Caching errors or empty answers: an outage becomes sticky for ``ttl`` seconds.
- A semantic cache shared across tenants or without a threshold study.
- ``hash(prompt)`` as the key: Python's ``hash`` of str is salted per process.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import re
from collections import Counter, OrderedDict
from typing import Any, Callable

from mockllm import MockLLM, ServerError
from simclock import now, run


class TTLCache:
    def __init__(self, ttl: float, max_entries: int, clock: Callable[[], float]) -> None:
        if ttl <= 0 or max_entries < 1:
            raise ValueError("need ttl > 0 and max_entries >= 1")
        self.ttl, self.max_entries, self.clock = ttl, max_entries, clock
        self._data: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self.hits = self.misses = 0

    def get(self, key: str) -> Any:
        entry = self._data.get(key)
        if entry is None or self.clock() >= entry[0]:       # expired AT expires_at
            if entry is not None:
                del self._data[key]
            self.misses += 1
            return None
        self._data.move_to_end(key)
        self.hits += 1
        return entry[1]

    def set(self, key: str, value: Any) -> None:
        self._data[key] = (self.clock() + self.ttl, value)
        self._data.move_to_end(key)
        while len(self._data) > self.max_entries:
            self._data.popitem(last=False)                  # least recently used


def cache_key(tenant: str, model: str, prompt: str, params: dict) -> str | None:
    if params.get("temperature", 0) > 0:
        return None
    blob = json.dumps([tenant, model, " ".join(prompt.split()), sorted(params.items())])
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


class CachedClient:
    def __init__(self, client: MockLLM, cache: TTLCache) -> None:
        self.client, self.cache = client, cache
        self._inflight: dict[str, asyncio.Future] = {}

    async def complete(self, tenant: str, prompt: str, **params: Any) -> str:
        key = cache_key(tenant, self.client.name, prompt, params)
        if key is None:
            return (await self.client.complete(prompt)).text
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        if key in self._inflight:                           # someone is already fetching it
            return await asyncio.shield(self._inflight[key])
        fut = asyncio.get_running_loop().create_future()
        self._inflight[key] = fut
        try:
            text = (await self.client.complete(prompt)).text
            self.cache.set(key, text)
            fut.set_result(text)
            return text
        except BaseException as exc:
            fut.set_exception(exc)
            fut.exception()                                 # mark retrieved if nobody waits
            raise
        finally:
            del self._inflight[key]


def _vec(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", text.lower()))


def cosine(a: Counter, b: Counter) -> float:
    dot = sum(a[t] * b[t] for t in a)
    na, nb = math.sqrt(sum(v * v for v in a.values())), math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


class SemanticCache:
    def __init__(self, threshold: float) -> None:
        self.threshold = threshold
        self._rows: list[tuple[str, Counter, str, str]] = []   # (tenant, vector, query, answer)

    def put(self, tenant: str, query: str, answer: str) -> None:
        self._rows.append((tenant, _vec(query), query, answer))

    def get(self, tenant: str, query: str) -> tuple[str, float] | None:
        q = _vec(query)
        best = max(((round(cosine(q, v), 4), a) for t, v, _, a in self._rows if t == tenant),
                   default=None)
        return (best[1], best[0]) if best and best[0] >= self.threshold else None


def main() -> None:
    t = 0.0
    c = TTLCache(ttl=10, max_entries=2, clock=lambda: t)
    c.set("a", 1)
    seen = []
    for t in (9.999, 10.0):
        seen.append((t, c.get("a")))
    print("TTL 10 set at 0 ->", seen)
    t = 20.0
    c.set("a", 1); c.set("b", 2); c.get("a"); c.set("c", 3)
    print("LRU, max 2: after get(a), set(c):", sorted(c._data))

    p = {"temperature": 0, "max_tokens": 64}
    print("\nkey differs by tenant:", cache_key("t1", "m", "hi", p) != cache_key("t2", "m", "hi", p))
    print("whitespace-normalised:", cache_key("t1", "m", "hi  there", p) == cache_key("t1", "m", "hi there", p))
    print("temperature 0.7 cacheable:", cache_key("t1", "m", "hi", {"temperature": 0.7}) is not None)

    async def herd(script):
        backend = MockLLM(script, latency=1.0)
        cc = CachedClient(backend, TTLCache(60, 100, now))
        res = await asyncio.gather(*(cc.complete("t1", "same question") for _ in range(5)),
                                   return_exceptions=True)
        again = await cc.complete("t1", "same question")
        return backend.calls(), [type(r).__name__ for r in res], again, now()
    print("\n5 concurrent identical misses:", run(herd([])))
    print("first fetch fails (503):     ", run(herd(["503"])))

    sc = SemanticCache(threshold=0.8)
    sc.put("t1", "What is the refund policy for EU orders?", "EU: 30 days")
    for tenant, q in [("t1", "what is the refund policy for EU orders"),
                      ("t1", "What's the refund window for orders in the EU?"),
                      ("t1", "What is the refund policy for US orders?"),
                      ("t2", "What is the refund policy for EU orders?")]:
        v = _vec(q)
        sim = max((cosine(v, row[1]) for row in sc._rows if row[0] == tenant), default=0.0)
        print(f"  {tenant} {q!r:<50} best sim (same tenant)={sim:.3f} -> {sc.get(tenant, q)}")


if __name__ == "__main__":
    main()
