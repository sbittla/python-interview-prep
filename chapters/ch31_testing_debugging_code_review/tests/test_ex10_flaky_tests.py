import pytest

M = "ex10_flaky_tests"


def test_order_dependence_found(load):
    m = load(M)
    assert m.order_dependent(m.SUITE, range(6)) == {"test_cache_starts_empty"}


def test_polluter_found(load):
    m = load(M)
    assert m.find_polluter(m.SUITE, "test_cache_starts_empty") == ["test_cache_put"]


def test_polluter_search_rejects_test_failing_alone(load):
    m = load(M)

    def always_fails(env):
        assert False

    with pytest.raises(ValueError):
        m.find_polluter({"x": always_fails, **m.SUITE}, "x")


def test_run_suite_resets_state_and_is_reproducible(load):
    m = load(M)
    order = list(m.SUITE)
    first = m.run_suite(m.SUITE, order, seed=3)
    assert first == m.run_suite(m.SUITE, order, seed=3)
    assert m.run_suite(m.SUITE, ["test_cache_starts_empty"])["test_cache_starts_empty"] == "pass"


def test_failure_rates_classify_the_flakes(load):
    m = load(M)
    assert m.failure_rate(m.test_cache_put, 50) == 0
    assert 0 < m.failure_rate(m.test_mean_of_samples, 100) < 100
    assert 0 < m.failure_rate(m.test_deadline_in_business_hours, 100) < 100
    assert m.failure_rate(m.test_mean_of_samples, 100, seed=1) == \
        m.failure_rate(m.test_mean_of_samples, 100, seed=1)


def test_fixed_suite_is_stable(load):
    m = load(M)
    assert m.order_dependent(m.FIXED, range(10)) == set()
    assert all(m.failure_rate(t, 100) == 0 for t in m.FIXED.values())
    for seed in range(5):
        assert set(m.run_suite(m.FIXED, list(reversed(m.FIXED)), seed).values()) == {"pass"}


@pytest.mark.parametrize("stamp, expected", [
    ((2026, 3, 2, 9, 0), True), ((2026, 3, 2, 16, 59), True), ((2026, 3, 2, 17, 0), False),
    ((2026, 3, 7, 12, 0), False),                     # Saturday
])
def test_business_hours_boundaries(load, stamp, expected):
    from datetime import datetime
    assert load(M).is_business_hours(datetime(*stamp)) is expected
