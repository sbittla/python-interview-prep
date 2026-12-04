import random

import pytest

NAME = "ex094_furthest_rooftop"


def test_examples(load):
    m = load(NAME)
    assert m.solve([4, 2, 7, 6, 9, 14, 12], 5, 1) == 4
    assert m.solve([4, 12, 2, 7, 3, 18, 20, 3, 19], 10, 2) == 7
    assert m.solve([3, 19], 87, 1) == 1


@pytest.mark.parametrize(
    "heights, bricks, ladders, expected",
    [
        ([5], 0, 0, 0),
        ([1, 2, 3], 0, 0, 0),
        ([3, 2, 1], 0, 0, 2),
        ([1, 5, 1, 5, 1, 5], 0, 5, 5),
        ([1, 3, 6, 10], 3, 1, 2),
        ([1, 3, 6, 10], 5, 1, 3),
    ],
)
def test_edge_cases(load, heights, bricks, ladders, expected):
    m = load(NAME)
    assert m.solve(heights, bricks, ladders) == expected
    assert m.minimal(heights, bricks, ladders) == expected
    assert m.binary_search(heights, bricks, ladders) == expected


def test_large(load):
    m = load(NAME)
    stairs = list(range(1, 100_001))
    assert m.solve(stairs, 50_000, 10) == 50_010


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(94)
    for _ in range(400):
        heights = [rng.randint(1, 10) for _ in range(rng.randint(1, 10))]
        bricks, ladders = rng.randint(0, 15), rng.randint(0, 3)
        expected = m.brute_force(heights, bricks, ladders)
        assert m.solve(heights, bricks, ladders) == expected
        assert m.minimal(heights, bricks, ladders) == expected
        assert m.binary_search(heights, bricks, ladders) == expected
