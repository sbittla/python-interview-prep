import random

import pytest

NAME = "ex048_max_run_time"


def test_examples(load):
    m = load(NAME)
    assert m.solve(2, [3, 3, 3]) == 4
    assert m.solve(2, [1, 1, 1, 1]) == 2
    assert m.solve(3, [10, 10, 3, 5]) == 8


@pytest.mark.parametrize("n, batteries, expected", [
    (2, [100, 1], 1),
    (3, [4, 7, 2], 2),
    (1, [5, 6], 11),
    (2, [10**9, 10**9, 10**9], 1_500_000_000),
])
def test_edge_cases(load, n, batteries, expected):
    m = load(NAME)
    assert m.solve(n, batteries) == expected
    assert m.minimal(n, batteries) == expected
    assert m.greedy(n, batteries) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(48)
    for _ in range(300):
        batteries = [rng.randint(1, 15) for _ in range(rng.randint(1, 8))]
        n = rng.randint(1, len(batteries))
        expected = m.brute_force(n, batteries)
        assert m.solve(n, batteries) == expected
        assert m.minimal(n, batteries) == expected
        assert m.greedy(n, batteries) == expected
