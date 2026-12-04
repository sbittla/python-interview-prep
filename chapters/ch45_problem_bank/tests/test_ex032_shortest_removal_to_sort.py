import random

import pytest

NAME = "ex032_shortest_removal_to_sort"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 3, 10, 4, 2, 3, 5]) == 3
    assert m.solve([5, 4, 3, 2, 1]) == 4
    assert m.solve([1, 2, 3]) == 0


@pytest.mark.parametrize("arr, expected", [
    ([], 0),
    ([7], 0),
    ([2, 2, 2], 0),
    ([1, 2, 3, 3, 0, 3], 1),
    ([10, 1, 2, 3], 1),
    ([1, 2, 3, 0], 1),
    ([2, 1], 1),
])
def test_edge_cases(load, arr, expected):
    m = load(NAME)
    assert m.solve(arr) == expected
    assert m.minimal(arr) == expected


def test_large_input_linear(load):
    m = load(NAME)
    arr = list(range(50_000)) + list(range(50_000))
    assert m.solve(arr) == 49_999


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(32)
    for _ in range(300):
        arr = [rng.randint(0, 6) for _ in range(rng.randint(0, 10))]
        expected = m.brute_force(arr)
        assert m.solve(arr) == expected
        assert m.minimal(arr) == expected
        assert m.with_flags(arr) == expected
