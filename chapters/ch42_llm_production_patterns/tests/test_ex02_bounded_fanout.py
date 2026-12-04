import asyncio

import pytest


def _fan(m, prompts, limit, **kw):
    client = m.MockLLM(**kw)

    async def go():
        res = await m.fan_out(client, prompts, limit)
        return res, m.now()
    res, t = m.run(go())
    return res, t, client


@pytest.mark.parametrize("limit, t, peak", [(1, 6.0, 1), (2, 3.0, 2), (4, 2.0, 4), (10, 1.0, 6)])
def test_limit_time_and_peak(load, limit, t, peak):
    m = load("ex02_bounded_fanout")
    res, took, client = _fan(m, [f"p{i}" for i in range(6)], limit)
    assert took == t and client.peak == peak
    assert [r.text for r in res] == [f"answer(p{i})" for i in range(6)]      # input order


def test_failures_are_values_in_order(load):
    m = load("ex02_bounded_fanout")
    res, _, _ = _fan(m, ["a", "b", "c"], 2, by_prompt={"b": ["400"]})
    assert isinstance(res[1], m.BadRequestError)
    assert m.summarize(res) == {"BadRequestError": 1, "ok": 2}


def test_all_calls_failing(load):
    m = load("ex02_bounded_fanout")
    res, _, client = _fan(m, [f"p{i}" for i in range(5)], 2, default="503")
    assert m.summarize(res) == {"ServerError": 5} and client.peak == 2


def test_empty_and_bad_limit(load):
    m = load("ex02_bounded_fanout")
    assert _fan(m, [], 3)[0] == []
    with pytest.raises(ValueError):
        m.run(m.fan_out(m.MockLLM(), ["a"], 0))


def test_plain_gather_raises_and_leaves_calls_running(load):
    m = load("ex02_bounded_fanout")
    client = m.MockLLM(by_prompt={"b": ["400"]})

    async def go():
        with pytest.raises(m.BadRequestError):
            await m.gather_all(client, ["a", "b", "c"])
        running = client.in_flight
        await asyncio.sleep(2)
        return running, client.calls("ok")
    assert m.run(go()) == (2, 2)


def test_summarize_counts_cancelled_error(load):
    m = load("ex02_bounded_fanout")
    assert m.summarize([asyncio.CancelledError(), "x"]) == {"CancelledError": 1, "ok": 1}
