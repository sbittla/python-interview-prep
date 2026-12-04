import random

import pytest

NAME = "ex045_kth_missing_positive"


def test_examples(load):
    m = load(NAME)
    assert m.solve([2, 3, 4, 7, 11], 5) == 9
    assert m.solve([1, 2, 3, 4], 2) == 6
    assert m.solve([], 3) == 3


@pytest.mark.parametrize("arr, k, expected", [
    ([5, 6], 4, 4),
    ([5, 6], 5, 7),
    ([2], 1, 1),
    ([1, 10**9], 10**9 - 2, 10**9 - 1),
    ([1], 10**9, 10**9 + 1),
])
def test_edge_cases(load, arr, k, expected):
    m = load(NAME)
    assert m.solve(arr, k) == expected
    assert m.minimal(arr, k) == expected
    assert m.linear(arr, k) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(45)
    for _ in range(400):
        arr = sorted(rng.sample(range(1, 40), rng.randint(0, 15)))
        k = rng.randint(1, 30)
        expected = m.brute_force(arr, k)
        assert m.solve(arr, k) == expected
        assert m.minimal(arr, k) == expected
        assert m.linear(arr, k) == expected
