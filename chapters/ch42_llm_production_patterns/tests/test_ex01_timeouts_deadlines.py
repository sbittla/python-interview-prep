import asyncio

import pytest


def _probe(m, latency, timeout):
    client = m.MockLLM(latency=latency)

    async def go():
        try:
            await m.call_with_timeout(client, "q", timeout)
            return "ok", m.now()
        except TimeoutError:
            return "timeout", m.now()
    return m.run(go()), client


@pytest.mark.parametrize("latency, expected", [
    (1.999, ("ok", 1.999)),
    (2.0, ("timeout", 2.0)),        # exactly at the boundary: the deadline timer fires first
    (2.001, ("timeout", 2.0)),
])
def test_timeout_boundary(load, latency, expected):
    m = load("ex01_timeouts_deadlines")
    result, client = _probe(m, latency, 2.0)
    assert result == expected
    if result[0] == "timeout":
        assert [e for _, _, e in client.log] == ["start", "cancelled"]


def test_hang_is_cancelled(load):
    m = load("ex01_timeouts_deadlines")
    client = m.MockLLM(["hang"])

    async def go():
        with pytest.raises(TimeoutError):
            await m.call_with_timeout(client, "q", 1.5)
        return m.now()
    assert m.run(go()) == 1.5
    assert client.log == [(0.0, "q", "start"), (1.5, "q", "cancelled")]


def test_nonpositive_timeout_does_not_call(load):
    m = load("ex01_timeouts_deadlines")
    client = m.MockLLM()

    async def go():
        with pytest.raises(TimeoutError):
            await m.call_with_timeout(client, "q", 0)
    m.run(go())
    assert client.log == []


def test_deadline_remaining_and_zero(load):
    m = load("ex01_timeouts_deadlines")

    async def go():
        d = m.Deadline(3.0)
        assert d.timeout_for(2.0) == 2.0
        await asyncio.sleep(2.5)
        assert d.remaining() == 0.5 and d.timeout_for(2.0) == 0.5
        await asyncio.sleep(0.5)
        assert d.remaining() == 0.0
        with pytest.raises(TimeoutError):
            d.timeout_for(2.0)                 # exactly at the deadline: refuse
    m.run(go())


def test_run_steps_shares_one_deadline(load):
    m = load("ex01_timeouts_deadlines")
    steps, script = ["a", "b", "c"], ["ok:1.5", "ok:1.9", "ok:1.9"]
    fixed = m.run(m.run_steps_fixed(m.MockLLM(script), steps, 2.0))
    assert fixed[-1] == ("c", "ok", 5.3)                       # blows a 4 s SLO
    out = m.run(m.run_steps(m.MockLLM(script), steps, 4.0, 2.0))
    assert out == [("a", "ok", 1.5), ("b", "ok", 3.4), ("c", "timeout", 4.0)]


def test_run_steps_skips_after_timeout(load):
    m = load("ex01_timeouts_deadlines")
    out = m.run(m.run_steps(m.MockLLM(["hang", "ok", "ok"]), ["a", "b", "c"], 10.0, 2.0))
    assert out == [("a", "timeout", 2.0), ("b", "skipped", 2.0), ("c", "skipped", 2.0)]


def test_hedged_cancels_loser(load):
    m = load("ex01_timeouts_deadlines")
    primary = m.MockLLM(["ok:5.0"], name="primary")
    backup = m.MockLLM(["ok:1.0"], name="backup")

    async def go():
        name, _ = await m.hedged(primary, backup, "q", 0.8)
        return name, m.now()
    assert m.run(go()) == ("backup", 1.8)
    assert [e for _, _, e in primary.log] == ["start", "cancelled"]


def test_hedged_fast_primary_never_hedges(load):
    m = load("ex01_timeouts_deadlines")
    primary, backup = m.MockLLM(["ok:0.5"], name="primary"), m.MockLLM(name="backup")
    name, _ = m.run(m.hedged(primary, backup, "q", 0.8))
    assert name == "primary" and backup.log == []


def test_hedged_all_fail(load):
    m = load("ex01_timeouts_deadlines")
    with pytest.raises(Exception) as info:
        m.run(m.hedged(m.MockLLM(["503:2"], name="p"), m.MockLLM(["503:2"], name="b"), "q", 0.5))
    assert type(info.value).__name__ == "ServerError"
