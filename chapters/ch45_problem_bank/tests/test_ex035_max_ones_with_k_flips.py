import random

import pytest

NAME = "ex035_max_ones_with_k_flips"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2) == 6
    assert m.solve([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3) == 10
    assert m.solve([0, 0, 0], 0) == 0


@pytest.mark.parametrize("bits, k, expected", [
    ([0, 0, 0], 2, 2),
    ([1, 0, 1], 0, 1),
    ([1, 0, 1], 5, 3),
    ([], 1, 0),
    ([1, 1, 1], 0, 3),
])
def test_edge_cases(load, bits, k, expected):
    m = load(NAME)
    assert m.solve(bits, k) == expected
    assert m.minimal(list(bits), k) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(35)
    for _ in range(400):
        bits = [rng.randint(0, 1) for _ in range(rng.randint(0, 15))]
        k = rng.randint(0, 5)
        expected = m.brute_force(bits, k)
        assert m.solve(bits, k) == expected
        assert m.minimal(bits, k) == expected
        assert m.prefix_bisect(bits, k) == expected
