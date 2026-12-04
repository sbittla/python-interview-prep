import random

import pytest

KW = dict(limit=2, timeout=2.0, attempts=3, base=0.5, cap=4.0)


def _batch(m, prompts, scripts=None, default="ok", **kw):
    primary = m.MockLLM(by_prompt=scripts or {}, default=default)
    args = {**KW, "rng": random.Random(3), **kw}

    async def go():
        rep = await m.process_batch(primary, prompts, **args)
        return rep, m.now()
    rep, t = m.run(go())
    return rep, t, primary


def test_example(load):
    m = load("ex06_partial_failure")
    rep, _, _ = _batch(m, ["c0", "c1", "c2"], {"c1": ["503", "ok"], "c2": ["400"]},
                       rng=random.Random(0), cap=4)
    assert [i.status for i in rep.items] == ["ok", "ok", "failed"]
    assert rep.coverage == 0.667 and rep.degraded
    assert rep.items[1].attempts == 2 and rep.items[2].attempts == 1


def test_all_failing_without_and_with_fallback(load):
    m = load("ex06_partial_failure")
    rep, _, primary = _batch(m, ["a", "b"], default="503")
    assert [i.status for i in rep.items] == ["failed", "failed"] and rep.coverage == 0.0
    assert primary.calls() == 6                             # attempts cap: 3 each
    rep, _, _ = _batch(m, ["a", "b"], default="503", fallback=m.MockLLM(name="small"))
    assert [i.status for i in rep.items] == ["fallback", "fallback"] and rep.degraded


def test_bad_request_not_retried_nor_fallback(load):
    m = load("ex06_partial_failure")
    fb = m.MockLLM(name="small")
    rep, _, primary = _batch(m, ["a"], {"a": ["400"]}, fallback=fb)
    assert rep.items[0].status == "failed" and primary.calls() == 1 and fb.log == []


def test_hang_times_out_then_retries(load):
    m = load("ex06_partial_failure")
    rep, _, _ = _batch(m, ["a"], {"a": ["hang", "ok"]})
    assert rep.items[0].status == "ok" and rep.items[0].attempts == 2


def test_peak_never_exceeds_limit(load):
    m = load("ex06_partial_failure")
    _, _, primary = _batch(m, [f"p{i}" for i in range(10)], {"p1": ["503", "ok"]}, limit=3)
    assert primary.peak == 3


def test_backoff_does_not_hold_the_slot(load):
    m = load("ex06_partial_failure")
    # limit 1: "a" fails at t=1 and backs off; "b" must use the free slot meanwhile.
    rep, _, primary = _batch(m, ["a", "b"], {"a": ["503", "ok"]}, limit=1, base=8.0, cap=8.0,
                             rng=random.Random(1))
    b_ok = [t for t, p, e in primary.log if p == "b" and e == "ok"]
    a_second = [t for t, p, e in primary.log if p == "a" and e == "start"][1]
    assert b_ok == [2.0] and a_second > 2.0
    assert [i.status for i in rep.items] == ["ok", "ok"]


def test_empty_batch_and_min_ok(load):
    m = load("ex06_partial_failure")
    rep, _, _ = _batch(m, [])
    assert rep.items == [] and rep.coverage == 1.0 and not rep.degraded
    rep, _, _ = _batch(m, ["a", "b", "c", "d"], {"d": ["400"]}, min_ok=0.75)
    assert rep.coverage == 0.75 and not rep.degraded


def test_retry_failed_only(load):
    m = load("ex06_partial_failure")
    primary = m.MockLLM(by_prompt={"c1": ["503", "503", "ok"], "c3": ["400"]})
    prompts = [f"c{i}" for i in range(4)]
    kw = {**KW, "attempts": 2}

    async def go():
        r1 = await m.process_batch(primary, prompts, rng=random.Random(3), **kw)
        before = primary.calls()
        r2 = await m.retry_failed(r1, primary, prompts, rng=random.Random(4), **kw)
        return r1, r2, primary.calls() - before
    r1, r2, extra = m.run(go())
    assert [i.status for i in r1.items] == ["ok", "failed", "ok", "failed"]
    assert [i.status for i in r2.items] == ["ok", "ok", "ok", "failed"]   # 400 not re-sent
    assert extra == 1 and r2.coverage == 0.75


def test_all_or_nothing_loses_everything(load):
    m = load("ex06_partial_failure")
    with pytest.raises(m.BadRequestError):
        m.run(m.all_or_nothing(m.MockLLM(by_prompt={"b": ["400"]}), ["a", "b", "c"]))
