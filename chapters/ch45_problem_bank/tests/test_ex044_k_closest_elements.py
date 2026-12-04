import random

import pytest

NAME = "ex044_k_closest_elements"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 3, 4, 5], 4, 3) == [1, 2, 3, 4]
    assert m.solve([1, 2, 3, 4, 5], 4, -1) == [1, 2, 3, 4]
    assert m.solve([1, 1, 2, 2, 2, 2, 2, 3, 3], 3, 3) == [2, 3, 3]


@pytest.mark.parametrize("arr, k, x, expected", [
    ([1, 2, 3, 4, 5], 2, 99, [4, 5]),
    ([1, 3], 1, 2, [1]),
    ([4], 1, 4, [4]),
    ([0, 0, 1, 2, 3, 3, 4, 7, 7, 8], 3, 5, [3, 3, 4]),
    ([1, 2, 3], 3, 100, [1, 2, 3]),
])
def test_edge_cases(load, arr, k, x, expected):
    m = load(NAME)
    assert m.solve(arr, k, x) == expected
    assert m.minimal(arr, k, x) == expected
    assert m.shrink_ends(arr, k, x) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(44)
    for _ in range(500):
        arr = sorted(rng.randint(-10, 10) for _ in range(rng.randint(1, 12)))
        k = rng.randint(1, len(arr))
        x = rng.randint(-14, 14)
        expected = m.brute_force(arr, k, x)
        assert m.solve(arr, k, x) == expected
        assert m.minimal(arr, k, x) == expected
        assert m.shrink_ends(arr, k, x) == expected
