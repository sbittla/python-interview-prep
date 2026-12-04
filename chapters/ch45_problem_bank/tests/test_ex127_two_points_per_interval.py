import random

import pytest

NAME = "ex127_two_points_per_interval"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 3], [1, 4], [2, 5], [3, 5]]) == 3
    assert m.solve([[1, 2], [2, 3], [2, 4], [4, 5]]) == 5
    assert m.solve([[0, 9]]) == 2


@pytest.mark.parametrize("intervals, expected", [
    ([], 0),
    ([[1, 5], [4, 5]], 2),
    ([[0, 1], [2, 3], [4, 5]], 6),
    ([[1, 3], [1, 3], [1, 3]], 2),
    ([[0, 10], [9, 10], [0, 1]], 4),
    ([[1, 2], [2, 4], [3, 4], [4, 6]], 5),   # end-tie order trap
])
def test_edge_cases(load, intervals, expected):
    m = load(NAME)
    assert m.solve(intervals) == expected
    assert m.minimal(intervals) == expected
    assert m.brute_force(intervals) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(127)
    for _ in range(300):
        intervals = []
        for _ in range(rng.randint(0, 6)):
            s = rng.randint(0, 7)
            intervals.append([s, rng.randint(s + 1, 9)])
        expected = m.brute_force(intervals)
        assert m.solve(intervals) == expected
        assert m.minimal(intervals) == expected
