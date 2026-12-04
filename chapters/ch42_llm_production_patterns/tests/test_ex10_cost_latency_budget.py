from decimal import Decimal

import pytest


def test_call_cost(load):
    m = load("ex10_cost_latency_budget")
    assert m.call_cost("example-large", 2000, 500) == Decimal("0.0135")
    assert m.call_cost("example-large", 2000, 500, cached_tokens=1500) == Decimal("0.00945")
    assert m.call_cost("example-small", 2000, 500) == Decimal("0.001125")
    assert m.call_cost("example-large", 0, 0) == 0
    assert m.call_cost("example-large", 1_000_000, 0) == Decimal("3")


def test_call_cost_invalid(load):
    m = load("ex10_cost_latency_budget")
    with pytest.raises(ValueError):
        m.call_cost("example-large", 10, 1, cached_tokens=11)
    with pytest.raises(KeyError):
        m.call_cost("unknown", 1, 1)


def test_ledger_preflight_uses_worst_case(load):
    m = load("ex10_cost_latency_budget")
    ledger = m.Ledger({"a": Decimal("0.05")})
    for _ in range(2):
        ledger.check("a", "example-large", 3000, 1000)
        ledger.record("a", "example-large", 3000, 800)
    assert ledger.spent["a"] == Decimal("0.042")
    with pytest.raises(m.BudgetExceeded):
        ledger.check("a", "example-large", 3000, 1000)      # 0.042 + 0.024 > 0.05
    assert ledger.tokens["a"] == [6000, 1600]


def test_ledger_exactly_on_budget_allowed(load):
    m = load("ex10_cost_latency_budget")
    ledger = m.Ledger({"a": Decimal("0.0135")})
    assert ledger.check("a", "example-large", 2000, 500) == Decimal("0.0135")
    ledger.record("a", "example-large", 2000, 500)
    with pytest.raises(m.BudgetExceeded):
        ledger.check("a", "example-large", 1, 0)


def test_decimal_accumulation_exact(load):
    m = load("ex10_cost_latency_budget")
    ledger = m.Ledger({"a": Decimal("1")})
    for _ in range(1000):
        ledger.record("a", "example-small", 4, 0)           # 0.000001 each
    assert ledger.spent["a"] == Decimal("0.001")


@pytest.mark.parametrize("budget, n", [(2.0, 81), (0.4, 1), (0.39, 0), (0.41, 1), (0.42, 2)])
def test_max_tokens_within(load, budget, n):
    m = load("ex10_cost_latency_budget")
    assert m.max_tokens_within(budget, 0.4, 0.02) == n
    if n:
        assert m.latency(0.4, 0.02, n) <= budget


def test_latency(load):
    m = load("ex10_cost_latency_budget")
    assert m.latency(0.4, 0.02, 1) == 0.4 and m.latency(0.4, 0.02, 81) == 2.0
    with pytest.raises(ValueError):
        m.latency(0.4, 0.02, 0)


def test_percentile_nearest_rank(load):
    m = load("ex10_cost_latency_budget")
    lat = [0.8, 0.9, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.4, 6.0]
    assert [m.percentile(lat, p) for p in (10, 50, 90, 95, 100)] == [0.8, 1.1, 2.4, 6.0, 6.0]
    assert m.percentile([5.0], 50) == 5.0
    with pytest.raises(ValueError):
        m.percentile([], 50)
