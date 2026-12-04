import random

import pytest

NAME = "ex130_range_bitwise_and"


def test_examples(load):
    m = load(NAME)
    assert m.solve(5, 7) == 4
    assert m.solve(0, 0) == 0
    assert m.solve(1, 2**31 - 1) == 0


@pytest.mark.parametrize("lo, hi, expected", [
    (9, 9, 9),
    (0, 100, 0),
    (7, 8, 0),
    (12, 15, 12),
    (2**30, 2**31 - 1, 2**30),
])
def test_edge_cases(load, lo, hi, expected):
    m = load(NAME)
    assert m.solve(lo, hi) == expected
    assert m.minimal(lo, hi) == expected
    assert m.clear_low_bits(lo, hi) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(130)
    for _ in range(1000):
        lo = rng.randint(0, 5000)
        hi = lo + rng.randint(0, 300)
        expected = m.brute_force(lo, hi)
        assert m.solve(lo, hi) == expected
        assert m.minimal(lo, hi) == expected
        assert m.clear_low_bits(lo, hi) == expected
