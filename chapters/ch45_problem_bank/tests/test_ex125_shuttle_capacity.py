import random

import pytest

NAME = "ex125_shuttle_capacity"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[2, 1, 5], [3, 3, 7]], 4) == 3
    assert m.solve([[2, 1, 5], [3, 3, 7]], 5) == -1
    assert m.solve([[3, 2, 7], [3, 7, 9], [8, 3, 9]], 11) == -1


@pytest.mark.parametrize("trips, capacity, expected", [
    ([], 1, -1),
    ([[5, 0, 3], [5, 3, 6]], 5, -1),      # alight before board
    ([[9, 4, 8]], 8, 4),
    ([[1, 0, 2], [1, 1, 3], [1, 1, 4]], 2, 1),
])
def test_edge_cases(load, trips, capacity, expected):
    m = load(NAME)
    assert m.solve(trips, capacity) == expected
    assert m.minimal(trips, capacity) == expected
    assert m.brute_force(trips, capacity) == expected
    assert m.difference_array(trips, capacity) == expected


def test_huge_markers(load):
    m = load(NAME)
    trips = [[1, 0, 10**9], [2, 5 * 10**8, 10**9]]
    assert m.solve(trips, 2) == 5 * 10**8
    assert m.solve(trips, 3) == -1


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(125)
    for _ in range(500):
        trips = []
        for _ in range(rng.randint(0, 8)):
            b = rng.randint(0, 10)
            trips.append([rng.randint(1, 5), b, rng.randint(b + 1, 12)])
        cap = rng.randint(1, 15)
        expected = m.brute_force(trips, cap)
        assert m.solve(trips, cap) == expected
        assert m.minimal(trips, cap) == expected
        assert m.difference_array(trips, cap) == expected
