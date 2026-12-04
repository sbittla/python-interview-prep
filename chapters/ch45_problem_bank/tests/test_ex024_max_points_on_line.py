import random

import pytest

NAME = "ex024_max_points_on_line"


def test_examples(load):
    m = load(NAME)
    assert m.solve([(1, 1), (2, 2), (3, 3)]) == 3
    assert m.solve([(1, 1), (3, 2), (5, 3), (4, 1), (2, 3), (1, 4)]) == 4
    assert m.solve([(0, 0), (0, 0), (1, 1)]) == 3


@pytest.mark.parametrize("points, expected", [
    ([], 0), ([(1, 2)], 1), ([(1, 2), (3, 4)], 2), ([(5, 5)] * 4, 4),
    ([(0, 0), (0, 1), (0, -7), (3, 3)], 3), ([(0, 0), (1, -1), (-1, 1), (2, 2)], 3),
    ([(0, 0), (10_000, 9_999), (-10_000, -9_999), (10_000, 10_000)], 3),
    ([(1, 1), (1, 1), (2, 3), (2, 3)], 4),
])
def test_edge_cases(load, points, expected):
    m = load(NAME)
    assert m.solve(points) == expected
    assert m.minimal(points) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(24)
    for _ in range(300):
        pts = [(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(rng.randint(0, 9))]
        expected = m.brute_force(pts)
        assert m.solve(pts) == expected
        assert m.minimal(pts) == expected
