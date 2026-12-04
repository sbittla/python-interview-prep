import random

import pytest

NAME = "ex113_dice_roll_target"


def test_examples(load):
    m = load(NAME)
    assert m.solve(1, 6, 3) == 1
    assert m.solve(2, 6, 7) == 6
    assert m.solve(30, 30, 500) == 222616187


@pytest.mark.parametrize("n, k, target, expected", [
    (2, 5, 10, 1), (3, 2, 7, 0), (1, 1, 1, 1), (4, 1, 3, 0), (4, 1, 4, 1), (30, 30, 1000, 0), (3, 6, 2, 0),
])
def test_edge_cases(load, n, k, target, expected):
    m = load(NAME)
    assert m.solve(n, k, target) == expected
    assert m.minimal(n, k, target) == expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(113)
    for _ in range(150):
        n, k = rng.randint(1, 5), rng.randint(1, 6)
        target = rng.randint(1, n * k + 2)
        expected = m.brute_force(n, k, target)
        assert m.memoised(n, k, target) == expected
        assert m.tabulated(n, k, target) == expected
        assert m.solve(n, k, target) == expected
        assert m.minimal(n, k, target) == expected
