import random
from decimal import Decimal

import pytest


@pytest.mark.parametrize("value, places, expected", [
    ("2.5", 0, "3"),
    ("0.5", 0, "1"),
    ("-2.5", 0, "-3"),
    ("0.125", 2, "0.13"),
    ("2.675", 2, "2.68"),                 # float 2.675 is stored just below
    ("2.674", 2, "2.67"),
    ("7", 2, "7.00"),
])
def test_round_half_up(load, value, places, expected):
    out = load("ex08_rounding_and_division").round_half_up(value, places)
    assert isinstance(out, Decimal) and str(out) == expected


@pytest.mark.parametrize("a, b, expected", [
    (-7, 2, -3), (7, -2, -3), (7, 2, 3), (-7, -2, 3),
    (-6, 3, -2), (0, -5, 0), (1, 2, 0), (-1, 2, 0),
])
def test_div_toward_zero(load, a, b, expected):
    assert load("ex08_rounding_and_division").div_toward_zero(a, b) == expected


def test_div_huge_ints_exact(load):
    m = load("ex08_rounding_and_division")
    big = 10**30 + 7
    assert m.div_toward_zero(-big, 1) == -big
    assert m.div_toward_zero(-big, 10) == -(10**29)


def test_div_matches_truncation_identity(load):
    m = load("ex08_rounding_and_division")
    rng = random.Random(8)
    for _ in range(500):
        a = rng.randint(-10**6, 10**6)
        b = rng.choice([x for x in range(-50, 51) if x])
        q = m.div_toward_zero(a, b)
        r = a - q * b
        assert abs(r) < abs(b) and (r == 0 or (r > 0) == (a > 0))


def test_buggy_versions(load):
    m = load("ex08_rounding_and_division")
    assert m.buggy_div_toward_zero(-7, 2) == -4
    assert m.buggy_round_half_up("2.5", 0) == 2           # half to even
    assert m.buggy_round_half_up("2.675", 2) == Decimal("2.67")
