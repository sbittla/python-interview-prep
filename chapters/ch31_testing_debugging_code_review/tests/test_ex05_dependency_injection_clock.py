import random
import time

import pytest

M = "ex05_dependency_injection_clock"


def test_burst_then_refill(load):
    m = load(M)
    clock = m.FakeClock(100.0)
    rl = m.RateLimiter(2, 1.0, clock)
    assert [rl.allow(), rl.allow(), rl.allow()] == [True, True, False]
    clock.advance(0.999)
    assert rl.allow() is False
    clock.advance(0.001)
    assert rl.allow() is True


def test_capacity_cap_after_long_idle(load):
    m = load(M)
    clock = m.FakeClock()
    rl = m.RateLimiter(3, 100.0, clock)
    clock.advance(10_000)
    assert sum(rl.allow() for _ in range(10)) == 3


def test_denied_requests_do_not_spend_tokens(load):
    m = load(M)
    clock = m.FakeClock()
    rl = m.RateLimiter(1, 1.0, clock)
    rl.allow()
    for _ in range(5):
        assert rl.allow() is False
    clock.advance(1.0)
    assert rl.allow() is True


@pytest.mark.parametrize("capacity, refill", [(0, 1.0), (-1, 1.0), (1, 0.0), (1, -0.5)])
def test_bad_config(load, capacity, refill):
    m = load(M)
    with pytest.raises(ValueError):
        m.RateLimiter(capacity, refill, m.FakeClock())


def test_replay(load):
    m = load(M)
    assert m.solve([(0, "r"), (0, "r"), (0.5, "r"), (1.0, "r")], 2, 1.0) == [True, True, False, True]


def test_backoff_seeded_and_bounded(load):
    m = load(M)
    a = m.backoff_delays(8, 0.5, 4.0, random.Random(1))
    assert a == m.backoff_delays(8, 0.5, 4.0, random.Random(1))
    assert len(a) == 8
    assert all(0 <= d <= min(4.0, 0.5 * 2 ** k) for k, d in enumerate(a))
    assert m.backoff_delays(0, 0.5, 4.0, random.Random(1)) == []


def test_default_clock_is_monotonic(load):
    m = load(M)
    rl = m.RateLimiter(1, 1.0)
    assert rl.allow() is True
    assert m.RateLimiter.__init__.__defaults__[-1] is time.monotonic


def test_exact_refill_after_fractional_steps(load):
    m = load(M)
    clock = m.FakeClock()
    rl = m.RateLimiter(1, 1.0, clock)
    assert rl.allow() is True
    for _ in range(9):
        clock.advance(0.1)
        assert rl.allow() is False
    clock.advance(0.1)                  # float clock reads 0.9999999999999999
    assert rl.allow() is True


def test_demo_timeline_matches_exact_arithmetic(load):
    m = load(M)
    clock = m.FakeClock()
    rl = m.RateLimiter(3, 1.0, clock)
    got = []
    for _ in range(8):
        got.append(rl.allow())
        clock.advance(0.4)
    assert got == [True, True, True, True, False, True, False, False]   # from Fraction maths
