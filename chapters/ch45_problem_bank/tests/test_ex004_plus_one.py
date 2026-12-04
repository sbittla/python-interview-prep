import random

import pytest

NAME = "ex004_plus_one"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 3]) == [1, 2, 4]
    assert m.solve([1, 9, 9]) == [2, 0, 0]
    assert m.solve([9, 9]) == [1, 0, 0]


@pytest.mark.parametrize("digits, expected", [
    ([0], [1]), ([9], [1, 0]), ([8, 9], [9, 0]), ([1, 0, 0], [1, 0, 1]),
])
def test_edge_cases(load, digits, expected):
    m = load(NAME)
    assert m.solve(digits) == expected
    assert m.minimal(digits) == expected


def test_does_not_mutate_and_long_input(load):
    m = load(NAME)
    d = [1, 9]
    m.solve(d)
    m.minimal(d)
    assert d == [1, 9]
    out = m.solve([9] * 10_000)
    assert out == [1] + [0] * 10_000


def test_random_matches_via_int(load):
    m = load(NAME)
    rng = random.Random(4)
    for _ in range(400):
        n = rng.randint(1, 12)
        digits = [rng.randint(1, 9)] + [rng.choice([9, 9, rng.randint(0, 9)]) for _ in range(n - 1)]
        expected = m.via_int(digits)
        assert m.solve(digits) == expected
        assert m.minimal(digits) == expected
