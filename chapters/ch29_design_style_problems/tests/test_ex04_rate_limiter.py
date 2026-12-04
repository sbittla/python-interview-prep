import random
import time

import pytest


@pytest.fixture
def m(load):
    return load("ex04_rate_limiter")


@pytest.fixture(autouse=True)
def no_wall_clock(monkeypatch):
    """Limiters must use the injected clock only."""
    def boom():
        raise AssertionError("limiter read the wall clock")
    for name in ("time", "monotonic", "perf_counter"):
        monkeypatch.setattr(time, name, boom)


def test_docstring_fixed_window(m):
    clock = m.FakeClock()
    rl = m.FixedWindowLimiter(limit=2, window=10, clock=clock)
    assert [rl.allow("u1") for _ in range(3)] == [True, True, False]
    clock.advance(10)
    assert rl.allow("u1")


def test_boundary_burst_patterns(m):
    times = [9.5, 9.6, 9.7, 10.0, 10.1, 10.2, 19.6, 25.0]
    sim = m.simulate
    assert sim(lambda c: m.FixedWindowLimiter(3, 10, c), times) == "11111101"
    assert sim(lambda c: m.SlidingLogLimiter(3, 10, c), times) == "11100011"
    assert sim(lambda c: m.SlidingWindowCounterLimiter(3, 10, c), times) == "11101011"
    assert sim(lambda c: m.TokenBucketLimiter(3, 0.3, c), times) == "11100011"


@pytest.mark.parametrize("cls", ["FixedWindowLimiter", "SlidingLogLimiter",
                                 "SlidingWindowCounterLimiter"])
def test_clients_are_independent(m, cls):
    clock = m.FakeClock()
    rl = getattr(m, cls)(1, 60, clock)
    assert rl.allow("a") and not rl.allow("a") and rl.allow("b")


def test_sliding_log_window_is_half_open(m):
    clock = m.FakeClock()
    rl = m.SlidingLogLimiter(1, 10, clock)
    assert rl.allow("u")
    clock.set(9.999)
    assert not rl.allow("u")
    clock.set(10)                       # t=0 is no longer inside (0, 10]
    assert rl.allow("u")


def test_sliding_log_rejections_are_not_logged(m):
    clock = m.FakeClock()
    rl = m.SlidingLogLimiter(2, 10, clock)
    rl.allow("u"); rl.allow("u")
    for t in range(1, 10):              # a client hammering while blocked
        clock.set(t)
        assert not rl.allow("u")
    clock.set(10)
    assert rl.allow("u")


def test_retry_after(m):
    clock = m.FakeClock()
    rl = m.SlidingLogLimiter(2, 60, clock)
    assert rl.retry_after("new") == 0.0
    rl.allow("a")
    clock.advance(5)
    rl.allow("a")
    clock.advance(25)
    assert rl.retry_after("a") == 30.0
    clock.advance(30)
    assert rl.retry_after("a") == 0.0 and rl.allow("a")


def ref_sliding_log(times, limit, window):
    accepted, out = [], []
    for t in times:
        ok = sum(1 for a in accepted if t - window < a <= t) < limit
        if ok:
            accepted.append(t)
        out.append("1" if ok else "0")
    return "".join(out)


def ref_fixed(times, limit, window):
    counts, out = {}, []
    for t in times:
        w = int(t // window)
        ok = counts.get(w, 0) < limit
        counts[w] = counts.get(w, 0) + ok
        out.append("1" if ok else "0")
    return "".join(out)


@pytest.mark.parametrize("seed", range(8))
def test_random_streams_match_reference(m, seed):
    rng = random.Random(seed)
    times = sorted(rng.choice([rng.randint(0, 60), rng.uniform(0, 60)]) for _ in range(120))
    limit, window = rng.randint(1, 6), rng.choice([3, 5, 10])
    assert m.simulate(lambda c: m.SlidingLogLimiter(limit, window, c), times) == \
        ref_sliding_log(times, limit, window)
    assert m.simulate(lambda c: m.FixedWindowLimiter(limit, window, c), times) == \
        ref_fixed(times, limit, window)


@pytest.mark.parametrize("seed", range(8))
def test_sliding_counter_never_exceeds_limit_per_aligned_window(m, seed):
    rng = random.Random(seed)
    times = sorted(rng.uniform(0, 100) for _ in range(300))
    out = m.simulate(lambda c: m.SlidingWindowCounterLimiter(4, 10, c), times)
    per_window = {}
    for t, bit in zip(times, out):
        per_window[int(t // 10)] = per_window.get(int(t // 10), 0) + (bit == "1")
    assert max(per_window.values()) <= 4


def test_token_bucket_burst_then_rate(m):
    clock = m.FakeClock()
    tb = m.TokenBucketLimiter(capacity=5, refill_rate=1.0, clock=clock)
    assert sum(tb.allow("x") for _ in range(10)) == 5
    allowed = 0
    for _ in range(10):
        clock.advance(0.5)
        allowed += tb.allow("x")
    assert allowed == 5
    clock.advance(1000)                  # refill is capped at capacity
    assert sum(tb.allow("x") for _ in range(10)) == 5


def test_token_bucket_cost(m):
    clock = m.FakeClock()
    tb = m.TokenBucketLimiter(capacity=4, refill_rate=1.0, clock=clock)
    assert tb.allow("x", cost=3) and not tb.allow("x", cost=3) and tb.allow("x", cost=1)
    assert not tb.allow("x", cost=5)     # more than capacity: never allowed
    clock.advance(100)
    assert not tb.allow("x", cost=5)
