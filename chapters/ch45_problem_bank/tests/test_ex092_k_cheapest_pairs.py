import random

import pytest

NAME = "ex092_k_cheapest_pairs"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 7, 11], [2, 4, 6], 3) == [(1, 2), (1, 4), (1, 6)]
    assert m.solve([1, 1, 2], [1, 2, 3], 2) == [(1, 1), (1, 1)]
    assert m.solve([1, 2], [3], 5) == [(1, 3), (2, 3)]


@pytest.mark.parametrize(
    "a, b, k, expected",
    [
        ([], [1, 2], 2, []),
        ([1, 2], [], 2, []),
        ([1, 2], [1, 2], 0, []),
        ([-5, 0, 5], [-5, 0, 5], 4, [(-5, -5), (-5, 0), (0, -5), (-5, 5)]),
        ([1, 1], [1, 1], 4, [(1, 1)] * 4),
    ],
)
def test_edge_cases(load, a, b, k, expected):
    m = load(NAME)
    assert m.solve(a, b, k) == expected
    assert m.minimal(a, b, k) == expected


def test_large_lists_small_k(load):
    m = load(NAME)
    big = list(range(100_000))
    assert m.solve(big, big, 3) == [(0, 0), (0, 1), (1, 0)]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(92)
    for _ in range(300):
        a = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 7)))
        b = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 7)))
        k = rng.randint(0, 60)
        expected = m.brute_force(a, b, k)
        assert m.solve(a, b, k) == expected
        assert m.minimal(a, b, k) == expected
