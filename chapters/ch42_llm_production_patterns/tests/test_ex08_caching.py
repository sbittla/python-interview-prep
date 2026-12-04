import asyncio

import pytest


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def test_ttl_boundary(load):
    m = load("ex08_caching")
    c = Clock()
    cache = m.TTLCache(10, 5, c)
    cache.set("k", "v")
    c.t = 9.999999
    assert cache.get("k") == "v"
    c.t = 10.0
    assert cache.get("k") is None                       # expired exactly at set + ttl
    assert (cache.hits, cache.misses) == (1, 1)


def test_set_refreshes_expiry(load):
    m = load("ex08_caching")
    c = Clock()
    cache = m.TTLCache(10, 5, c)
    cache.set("k", 1)
    c.t = 8
    cache.set("k", 2)
    c.t = 17.5
    assert cache.get("k") == 2


def test_lru_eviction(load):
    m = load("ex08_caching")
    cache = m.TTLCache(100, 2, Clock())
    cache.set("a", 1); cache.set("b", 2)
    cache.get("a")
    cache.set("c", 3)
    assert cache.get("b") is None and cache.get("a") == 1 and cache.get("c") == 3


def test_bad_args(load):
    m = load("ex08_caching")
    with pytest.raises(ValueError):
        m.TTLCache(0, 1, Clock())
    with pytest.raises(ValueError):
        m.TTLCache(1, 0, Clock())


def test_cache_key(load):
    m = load("ex08_caching")
    p = {"temperature": 0, "max_tokens": 64}
    k = m.cache_key("t1", "m", "hi  there\n", p)
    assert k == m.cache_key("t1", "m", "hi there", {"max_tokens": 64, "temperature": 0})
    assert k != m.cache_key("t2", "m", "hi there", p)
    assert k != m.cache_key("t1", "m2", "hi there", p)
    assert k != m.cache_key("t1", "m", "hi there", {**p, "max_tokens": 65})
    assert m.cache_key("t1", "m", "hi", {"temperature": 0.7}) is None
    assert m.cache_key("t1", "m", "hi", {}) is not None


def test_single_flight(load):
    m = load("ex08_caching")
    backend = m.MockLLM()

    async def go():
        cc = m.CachedClient(backend, m.TTLCache(60, 10, m.now))
        res = await asyncio.gather(*(cc.complete("t", "q") for _ in range(5)))
        res.append(await cc.complete("t", "q"))
        return res, m.now()
    res, t = m.run(go())
    assert backend.calls() == 1 and t == 1.0 and set(res) == {"answer(q)"}


def test_errors_not_cached(load):
    m = load("ex08_caching")
    backend = m.MockLLM(["503"])

    async def go():
        cc = m.CachedClient(backend, m.TTLCache(60, 10, m.now))
        res = await asyncio.gather(*(cc.complete("t", "q") for _ in range(3)),
                                   return_exceptions=True)
        again = await cc.complete("t", "q")
        return [type(r).__name__ for r in res], again
    names, again = m.run(go())
    assert names == ["ServerError"] * 3 and again == "answer(q)" and backend.calls() == 2


def test_temperature_bypasses_cache(load):
    m = load("ex08_caching")
    backend = m.MockLLM()

    async def go():
        cc = m.CachedClient(backend, m.TTLCache(60, 10, m.now))
        await cc.complete("t", "q", temperature=0.9)
        await cc.complete("t", "q", temperature=0.9)
    m.run(go())
    assert backend.calls() == 2


def test_cached_client_expiry(load):
    m = load("ex08_caching")
    backend = m.MockLLM()

    async def go():
        cc = m.CachedClient(backend, m.TTLCache(10, 10, m.now))
        await cc.complete("t", "q")                     # cached at t=1, expires at 11
        await asyncio.sleep(10.0)
        await cc.complete("t", "q")                     # t=11: exactly expired -> miss
    m.run(go())
    assert backend.calls() == 2


def test_semantic_cache(load):
    m = load("ex08_caching")
    sc = m.SemanticCache(0.8)
    assert sc.get("t1", "anything") is None
    sc.put("t1", "What is the refund policy for EU orders?", "EU: 30 days")
    assert sc.get("t1", "what is the refund policy for EU orders") == ("EU: 30 days", 1.0)
    assert sc.get("t1", "What's the refund window for orders in the EU?") is None
    assert sc.get("t1", "What is the refund policy for US orders?") == ("EU: 30 days", 0.875)
    assert sc.get("t2", "What is the refund policy for EU orders?") is None
    assert m.SemanticCache(0.9).get("t1", "x") is None
