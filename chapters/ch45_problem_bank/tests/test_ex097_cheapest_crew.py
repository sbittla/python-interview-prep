import math
import random

import pytest

NAME = "ex097_cheapest_crew"


def test_examples(load):
    m = load(NAME)
    assert math.isclose(m.solve([10, 20, 5], [70, 50, 30], 2), 105.0)
    assert math.isclose(m.solve([3, 1, 10, 10, 1], [4, 8, 2, 2, 7], 3), 92 / 3)
    assert m.solve([4], [8], 1) == 8.0


@pytest.mark.parametrize(
    "quality, wage, k, expected",
    [
        ([1, 2, 3], [3, 2, 1], 3, 18.0),
        ([5, 5, 5], [10, 20, 30], 1, 10.0),
        ([2, 2], [4, 4], 2, 8.0),
        ([1, 100], [1, 100], 1, 1.0),
    ],
)
def test_edge_cases(load, quality, wage, k, expected):
    m = load(NAME)
    assert math.isclose(m.solve(quality, wage, k), expected)
    assert math.isclose(m.minimal(quality, wage, k), expected)
    assert math.isclose(m.captain_scan(quality, wage, k), expected)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(97)
    for _ in range(300):
        n = rng.randint(1, 7)
        quality = [rng.randint(1, 10) for _ in range(n)]
        wage = [rng.randint(1, 30) for _ in range(n)]
        k = rng.randint(1, n)
        expected = m.brute_force(quality, wage, k)
        assert math.isclose(m.solve(quality, wage, k), expected, rel_tol=1e-9)
        assert math.isclose(m.minimal(quality, wage, k), expected, rel_tol=1e-9)
        assert math.isclose(m.captain_scan(quality, wage, k), expected, rel_tol=1e-9)
