import asyncio

import pytest


def test_example_admission_times(load):
    m = load("ex07_quota_handling")
    assert m.run(m.admit_all(m.TokenQuota(60, 600), [300, 300, 200, 50])) == [0.0, 0.0, 20.0, 25.0]


def test_request_limit_binds(load):
    m = load("ex07_quota_handling")
    assert m.run(m.admit_all(m.TokenQuota(2, 6000), [10, 10, 10])) == [0.0, 0.0, 30.0]


def test_exactly_capacity_at_start_then_too_big(load):
    m = load("ex07_quota_handling")
    assert m.run(m.admit_all(m.TokenQuota(60, 600), [600])) == [0.0]

    async def go():
        with pytest.raises(ValueError):
            await m.TokenQuota(60, 600).acquire(601)
        return m.now()
    assert m.run(go()) == 0.0                           # rejected at once, no waiting


def test_refill_caps_at_capacity(load):
    m = load("ex07_quota_handling")

    async def go():
        q = m.TokenQuota(60, 600)
        await q.acquire(600)
        await asyncio.sleep(1000)                       # long idle: refill stops at 600
        t1 = await q.acquire(600)
        t2 = await q.acquire(10)
        return t1, t2
    assert m.run(go()) == (1000.0, 1001.0)


def test_settle_refund_and_overage(load):
    m = load("ex07_quota_handling")

    async def go():
        q = m.TokenQuota(60, 600)
        await q.acquire(500)
        q.settle(500, 120)                              # refund 380 -> level 480
        a = await q.acquire(400)
        q.settle(100, 300)                              # overage 200 -> level -120
        lvl = round(q.level["tok"], 6)
        b = await q.acquire(30)                         # needs 150 tokens of refill = 15 s
        return a, lvl, b
    assert m.run(go()) == (0.0, -120.0, 15.0)


def test_settle_never_exceeds_capacity(load):
    m = load("ex07_quota_handling")

    async def go():
        q = m.TokenQuota(60, 600)
        await q.acquire(10)
        q.settle(1000, 0)
        return q.level["tok"]
    assert m.run(go()) == 600.0


def test_pause_is_shared(load):
    m = load("ex07_quota_handling")

    async def go():
        q = m.TokenQuota(600, 60000)
        await q.acquire(10)
        q.pause(4.0)
        q.pause(1.0)                                    # a shorter pause does not shorten it
        return await m.admit_all(q, [10, 10])
    assert m.run(go()) == [4.0, 4.0]


def test_fifo_head_of_line(load):
    m = load("ex07_quota_handling")
    # the big request queued first makes the small one wait behind it
    assert m.run(m.admit_all(m.TokenQuota(60, 600), [600, 500, 10])) == [0.0, 50.0, 51.0]


def test_invalid(load):
    m = load("ex07_quota_handling")
    with pytest.raises(ValueError):
        m.TokenQuota(0, 10)
    assert m.rpm_only_overshoot([300, 300, 200, 50], 60, 600) == 250
