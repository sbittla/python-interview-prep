import random

import pytest

NAME = "ex117_min_cost_stick_cuts"


def test_examples(load):
    m = load(NAME)
    assert m.solve(7, [1, 3, 4, 5]) == 16
    assert m.solve(9, [5, 6, 1, 4, 2]) == 22
    assert m.solve(10, []) == 0


@pytest.mark.parametrize("length, cuts, expected", [(10, [3], 10), (10**6, [1], 10**6), (28, [9, 13, 18, 23], 65)])
def test_edge_cases(load, length, cuts, expected):
    m = load(NAME)
    assert m.solve(length, cuts) == expected
    assert m.minimal(length, cuts) == expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(117)
    for _ in range(150):
        length = rng.randint(2, 40)
        cuts = rng.sample(range(1, length), min(length - 1, rng.randint(0, 6)))
        expected = m.brute_force(length, cuts)
        assert m.memoised(length, cuts) == expected
        assert m.solve(length, cuts) == expected
        assert m.minimal(length, cuts) == expected
