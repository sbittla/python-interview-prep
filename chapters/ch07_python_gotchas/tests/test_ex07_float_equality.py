import pytest


@pytest.mark.parametrize("payments, total, expected", [
    ([0.1, 0.2], 0.3, True),
    ([0.1] * 10, 1.0, True),
    ([0.1, 0.2], 0.31, False),
    ([], 0.0, True),                      # needs abs_tol: rel_tol alone fails near 0
    ([0.1, -0.1], 0.0, True),
    ([1e6, 0.01], 1_000_000.01, True),
])
def test_is_settled(load, payments, total, expected):
    assert load("ex07_float_equality").is_settled(payments, total) is expected


@pytest.mark.parametrize("prices, expected", [
    (["0.10", "0.20"], "0.30"),
    (["1.05", "2.10", "0.85"], "4.00"),
    (["-0.10", "0.10"], "0.00"),
    (["5"], "5"),
    ([], "0"),
])
def test_exact_total(load, prices, expected):
    assert load("ex07_float_equality").exact_total(prices) == expected


def test_buggy_versions(load):
    m = load("ex07_float_equality")
    assert m.buggy_is_settled([0.1, 0.2], 0.3) is False
    assert m.buggy_exact_total(["0.10", "0.20"]) == "0.30000000000000004"
