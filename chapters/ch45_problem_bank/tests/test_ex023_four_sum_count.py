import random

import pytest

NAME = "ex023_four_sum_count"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2], [-2, -1], [-1, 2], [0, 2]) == 2
    assert m.solve([0], [0], [0], [0]) == 1
    assert m.solve([1, 1], [1], [1], [1], target=4) == 2


@pytest.mark.parametrize("lists, target, expected", [
    (([], [1], [1], [1]), 0, 0), (([0, 0], [0, 0], [0, 0], [0, 0]), 0, 16),
    (([1], [2], [3], [4]), 10, 1), (([1], [2], [3], [4]), 0, 0),
    (([-(2**28)], [2**28], [0], [0]), 0, 1),
])
def test_edge_cases(load, lists, target, expected):
    m = load(NAME)
    assert m.solve(*lists, target=target) == expected
    assert m.minimal(*lists, target=target) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(23)
    for _ in range(300):
        lists = [[rng.randint(-3, 3) for _ in range(rng.randint(0, 5))] for _ in range(4)]
        target = rng.randint(-3, 3)
        expected = m.brute_force(*lists, target)
        assert m.three_loops(*lists, target) == expected
        assert m.solve(*lists, target) == expected
        assert m.minimal(*lists, target) == expected
