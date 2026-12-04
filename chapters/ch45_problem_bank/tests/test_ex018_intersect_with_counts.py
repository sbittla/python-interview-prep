import random

import pytest

NAME = "ex018_intersect_with_counts"


def test_examples(load):
    m = load(NAME)
    assert m.solve([1, 2, 2, 1], [2, 2]) == [2, 2]
    assert m.solve([4, 9, 5], [9, 4, 9, 8, 4]) == [9, 4]
    assert m.solve([1, 1, 1], [1]) == [1]


@pytest.mark.parametrize("a, b, expected", [
    ([], [1], []), ([1], [], []), ([1, 2], [3, 4], []), ([-1, 0, -1], [-1, -1, -1, 0], [-1, -1, 0]),
    ([3, 1, 2], [2, 1, 3], [2, 1, 3]),
])
def test_edge_cases(load, a, b, expected):
    m = load(NAME)
    assert m.solve(a, b) == expected
    assert m.minimal(a, b) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(18)
    for _ in range(600):
        a = [rng.randint(-2, 4) for _ in range(rng.randint(0, 10))]
        b = [rng.randint(-2, 4) for _ in range(rng.randint(0, 10))]
        expected = m.brute_force(a, b)
        assert m.solve(a, b) == expected
        assert m.minimal(a, b) == expected
        assert m.sorted_two_pointers(a, b) == sorted(expected)
