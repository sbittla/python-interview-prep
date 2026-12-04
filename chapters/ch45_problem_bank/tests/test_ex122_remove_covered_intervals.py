import random

import pytest

NAME = "ex122_remove_covered_intervals"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 4], [3, 6], [2, 8]]) == 2
    assert m.solve([[1, 4], [2, 3]]) == 1
    assert m.solve([[1, 2], [1, 2]]) == 1


@pytest.mark.parametrize("intervals, expected", [
    ([], 0),
    ([[1, 3], [1, 5]], 1),           # same start: shorter one is covered
    ([[1, 3], [3, 5]], 2),           # touching only
    ([[2, 5], [2, 5], [2, 5]], 1),
    ([[1, 10], [2, 3], [4, 5], [6, 7]], 1),
])
def test_edge_cases(load, intervals, expected):
    m = load(NAME)
    assert m.solve(intervals) == expected
    assert m.minimal(intervals) == expected
    assert m.brute_force(intervals) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(122)
    for _ in range(500):
        intervals = []
        for _ in range(rng.randint(0, 10)):
            a = rng.randint(0, 8)
            intervals.append([a, rng.randint(a + 1, 10)])
        expected = m.brute_force(intervals)
        assert m.solve(intervals) == expected
        assert m.minimal(intervals) == expected
