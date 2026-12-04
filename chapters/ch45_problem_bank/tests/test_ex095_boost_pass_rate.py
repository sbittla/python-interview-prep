import math
import random

import pytest

NAME = "ex095_boost_pass_rate"


def test_examples(load):
    m = load(NAME)
    assert round(m.solve([(1, 2), (3, 5), (2, 2)], 2), 5) == 0.78333
    assert round(m.solve([(2, 4), (3, 9), (4, 5), (2, 10)], 4), 5) == 0.53485
    assert m.solve([(1, 1)], 3) == 1.0


@pytest.mark.parametrize(
    "classes, extra, expected",
    [
        ([(0, 3), (0, 1)], 0, 0.0),
        ([(0, 1), (0, 1)], 3, (2 / 3 + 1 / 2) / 2),
        ([(5, 5), (0, 1)], 1, (1 + 1 / 2) / 2),
    ],
)
def test_edge_cases(load, classes, extra, expected):
    m = load(NAME)
    assert math.isclose(m.solve(classes, extra), expected)
    assert math.isclose(m.minimal(classes, extra), expected)


def test_input_not_mutated(load):
    m = load(NAME)
    classes = [(1, 2), (3, 5)]
    m.solve(classes, 3)
    assert classes == [(1, 2), (3, 5)]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(95)
    for _ in range(200):
        classes = []
        for _ in range(rng.randint(1, 4)):
            t = rng.randint(1, 6)
            classes.append((rng.randint(0, t), t))
        extra = rng.randint(0, 5)
        expected = m.brute_force(classes, extra)
        assert math.isclose(m.solve(classes, extra), expected, abs_tol=1e-12)
        assert math.isclose(m.minimal(classes, extra), expected, abs_tol=1e-12)
        assert math.isclose(m.linear_greedy(classes, extra), expected, abs_tol=1e-12)
