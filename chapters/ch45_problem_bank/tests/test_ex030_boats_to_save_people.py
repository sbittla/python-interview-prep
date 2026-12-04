import random

import pytest

NAME = "ex030_boats_to_save_people"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2], 3) == 1
    assert m.solve([3, 2, 2, 1], 3) == 3
    assert m.solve([3, 5, 3, 4], 5) == 4


@pytest.mark.parametrize("weights, limit, expected", [
    ([], 4, 0),
    ([2, 2], 4, 1),
    ([5, 5, 5], 5, 3),
    ([1, 1, 1, 1, 1], 10, 3),
    ([4], 9, 1),
])
def test_edge_cases(load, weights, limit, expected):
    m = load(NAME)
    assert m.solve(weights, limit) == expected
    assert m.minimal(weights, limit) == expected
    assert m.counting_version(weights, limit) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(30)
    for _ in range(200):
        limit = rng.randint(1, 10)
        weights = [rng.randint(1, limit) for _ in range(rng.randint(0, 9))]
        expected = m.brute_force(weights, limit)
        assert m.solve(weights, limit) == expected
        assert m.minimal(weights, limit) == expected
        assert m.counting_version(weights, limit) == expected
