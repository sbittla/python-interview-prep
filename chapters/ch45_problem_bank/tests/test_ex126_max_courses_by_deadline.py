import random

import pytest

NAME = "ex126_max_courses_by_deadline"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[100, 200], [200, 1300], [1000, 1250], [2000, 3200]]) == 3
    assert m.solve([[1, 2]]) == 1
    assert m.solve([[3, 2], [4, 3]]) == 0


@pytest.mark.parametrize("courses, expected", [
    ([], 0),
    ([[5, 5], [1, 5], [1, 6]], 2),       # must swap out the 5
    ([[2, 3], [2, 3], [2, 4]], 2),
    ([[1, 1], [1, 1], [1, 1]], 1),
    ([[7, 7]], 1),
])
def test_edge_cases(load, courses, expected):
    m = load(NAME)
    assert m.solve(courses) == expected
    assert m.minimal(courses) == expected
    assert m.dp(courses) == expected
    assert m.brute_force(courses) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(126)
    for _ in range(300):
        courses = [[rng.randint(1, 6), rng.randint(1, 15)] for _ in range(rng.randint(0, 8))]
        expected = m.brute_force(courses)
        assert m.solve(courses) == expected
        assert m.minimal(courses) == expected
        assert m.dp(courses) == expected
