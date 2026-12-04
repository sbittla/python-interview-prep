import random

import pytest


@pytest.mark.parametrize("k", range(8))
def test_jitter_bounds_seeded(load, k):
    m = load("ex03_backoff_idempotency")
    rng = random.Random(123)
    base, cap = 0.5, 8.0
    ceiling = min(cap, base * 2 ** k)
    full = [m.full_jitter(k, base, cap, rng) for _ in range(300)]
    equal = [m.equal_jitter(k, base, cap, rng) for _ in range(300)]
    assert all(0 <= d <= ceiling for d in full)
    assert all(ceiling / 2 <= d <= ceiling for d in equal)
    assert m.no_jitter(k, base, cap) == ceiling


def test_decorrelated_bounds(load):
    m = load("ex03_backoff_idempotency")
    rng, prev = random.Random(5), 0.5
    for _ in range(200):
        prev = m.decorrelated_jitter(prev, 0.5, 8.0, rng)
        assert 0.5 <= prev <= 8.0


def test_seeded_value(load):
    m = load("ex03_backoff_idempotency")
    assert round(m.full_jitter(3, 0.5, 10, random.Random(0)), 4) == 3.3777


def test_herd(load):
    m = load("ex03_backoff_idempotency")
    assert m.herd(100, "none", random.Random(1)) == 100
    assert m.herd(100, "full", random.Random(1)) < 25


def _retry(m, script, **kw):
    client = m.MockLLM(script)
    args = dict(max_attempts=4, base=0.5, cap=8.0, rng=random.Random(7), timeout=2.0)
    args.update(kw)
    return client, m.run(m.retry_call(client, "q", **args))


def test_retry_cap_and_no_sleep_after_last(load):
    m = load("ex03_backoff_idempotency")
    client = m.MockLLM(["503"] * 10)

    async def go():
        with pytest.raises(m.RetryError) as info:
            await m.retry_call(client, "q", max_attempts=3, base=0.5, cap=8.0,
                               rng=random.Random(7), timeout=2.0)
        return info.value, m.now()
    err, t = m.run(go())
    assert client.calls() == 3 and len(err.log) == 3
    assert isinstance(err.last, m.ServerError)
    last_attempt_end = float(err.log[-1].split()[0][2:])
    assert t == pytest.approx(last_attempt_end, abs=1e-5)   # no sleep after the last failure


def test_single_attempt(load):
    m = load("ex03_backoff_idempotency")
    with pytest.raises(m.RetryError):
        _retry(m, ["503", "ok"], max_attempts=1)


def test_bad_request_not_retried(load):
    m = load("ex03_backoff_idempotency")
    client = m.MockLLM(["400", "ok"])
    with pytest.raises(m.BadRequestError):
        m.run(m.retry_call(client, "q", max_attempts=4, base=0.5, cap=8, rng=random.Random(1),
                           timeout=2))
    assert client.calls() == 1


def test_retry_after_is_a_floor(load):
    m = load("ex03_backoff_idempotency")
    _, (resp, log) = _retry(m, ["429:3", "ok"])
    assert log == ["t=0 attempt 1: RateLimitError", "t=4 attempt 2: ok"]   # 3 s wait + 1 s call


def test_timeout_is_retried(load):
    m = load("ex03_backoff_idempotency")
    _, (resp, log) = _retry(m, ["hang", "ok"])
    assert log[0] == "t=2 attempt 1: TimeoutError" and log[1].endswith("ok")


def test_delays_within_jitter_bounds(load):
    m = load("ex03_backoff_idempotency")
    _, (resp, log) = _retry(m, ["503", "503", "503", "ok"], max_attempts=4)
    times = [float(line.split()[0][2:]) for line in log]
    gaps = [round(b - a - 1.0, 6) for a, b in zip(times, times[1:])]   # minus 1 s latency
    assert all(-1e-5 <= g <= 0.5 * 2 ** k + 1e-5 for k, g in enumerate(gaps))   # log has 6 digits


@pytest.mark.parametrize("key, executions, events", [
    (None, 2, ["start", "ServerError", "start", "ok"]),
    ("req-1", 1, ["start", "ServerError", "replayed"]),
])
def test_idempotency_key(load, key, executions, events):
    m = load("ex03_backoff_idempotency")
    client, (resp, _) = _retry(m, ["lost", "ok"], idempotency_key=key)
    assert client.executions == executions
    assert [e for _, _, e in client.log] == events
    assert resp.text == "answer(q)"
