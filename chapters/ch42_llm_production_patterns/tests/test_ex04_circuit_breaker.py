import pytest


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_opens_at_threshold_exactly(load):
    m = load("ex04_circuit_breaker")
    c = Clock()
    cb = m.CircuitBreaker(3, 5.0, c)
    cb.on_failure(); cb.on_failure()
    assert cb.state == "closed"
    cb.on_failure()
    assert cb.state == "open"
    with pytest.raises(m.CircuitOpenError):
        cb.before_call()


def test_success_resets_consecutive_count(load):
    m = load("ex04_circuit_breaker")
    cb = m.CircuitBreaker(2, 5.0, Clock())
    for _ in range(5):
        cb.on_failure(); cb.on_success()
    assert cb.state == "closed" and cb.failures == 0


def test_half_open_at_cooldown_boundary(load):
    m = load("ex04_circuit_breaker")
    c = Clock()
    cb = m.CircuitBreaker(1, 5.0, c)
    c.t = 1.0
    cb.on_failure()
    c.t = 5.999999
    assert cb.state == "open"
    c.t = 6.0
    assert cb.state == "half_open"


def test_half_open_single_probe_then_close(load):
    m = load("ex04_circuit_breaker")
    c = Clock()
    cb = m.CircuitBreaker(1, 5.0, c)
    cb.on_failure()
    c.t = 5.0
    cb.before_call()                                # the probe
    with pytest.raises(m.CircuitOpenError):
        cb.before_call()                            # second caller fails fast
    cb.on_success()
    assert cb.state == "closed"
    cb.before_call()                                # closed: anyone may call
    assert [(a, b) for _, a, b in cb.transitions] == [
        ("closed", "open"), ("open", "half_open"), ("half_open", "closed")]


def test_failed_probe_reopens_with_fresh_cooldown(load):
    m = load("ex04_circuit_breaker")
    c = Clock()
    cb = m.CircuitBreaker(1, 5.0, c)
    cb.on_failure()
    c.t = 5.0
    cb.before_call()
    c.t = 5.5
    cb.on_failure()
    assert cb.state == "open" and cb.opened_at == 5.5
    c.t = 10.4
    assert cb.state == "open"
    c.t = 10.5
    assert cb.state == "half_open"


def test_half_open_max_two(load):
    m = load("ex04_circuit_breaker")
    c = Clock()
    cb = m.CircuitBreaker(1, 1.0, c, half_open_max=2)
    cb.on_failure()
    c.t = 1.0
    cb.before_call(); cb.before_call()
    with pytest.raises(m.CircuitOpenError):
        cb.before_call()


def test_bad_request_does_not_trip_and_frees_probe(load):
    m = load("ex04_circuit_breaker")

    async def go():
        cb = m.CircuitBreaker(1, 5.0, clock=m.now)
        with pytest.raises(m.BadRequestError):
            await cb.call(m.MockLLM(["400"]).complete, "x")
        assert cb.state == "closed"
        with pytest.raises(m.ServerError):
            await cb.call(m.MockLLM(["503"]).complete, "x")
        assert cb.state == "open"
        with pytest.raises(m.CircuitOpenError):
            await cb.call(m.MockLLM().complete, "x")
        await m.asyncio.sleep(5.0)
        with pytest.raises(m.BadRequestError):          # probe slot used, then freed
            await cb.call(m.MockLLM(["400"]).complete, "x")
        assert cb.state == "half_open"
        await cb.call(m.MockLLM().complete, "x")
        return cb.state
    assert m.run(go()) == "closed"


def test_invalid_args(load):
    m = load("ex04_circuit_breaker")
    with pytest.raises(ValueError):
        m.CircuitBreaker(0, 1.0, Clock())
    with pytest.raises(ValueError):
        m.CircuitBreaker(1, 0, Clock())
