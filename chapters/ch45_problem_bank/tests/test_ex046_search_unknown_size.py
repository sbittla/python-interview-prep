import math
import random

import pytest

NAME = "ex046_search_unknown_size"
DATA = [-1, 0, 3, 5, 9, 12]


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.Reader(DATA), 9) == 4
    assert m.solve(m.Reader(DATA), 2) == -1
    assert m.solve(m.Reader([]), 7) == -1


@pytest.mark.parametrize("target, expected", [(-1, 0), (12, 5), (13, -1), (-5, -1), (5, 3)])
def test_edge_cases(load, target, expected):
    m = load(NAME)
    assert m.solve(m.Reader(DATA), target) == expected
    assert m.minimal(m.Reader(DATA), target) == expected
    assert m.length_first(m.Reader(DATA), target) == expected


def test_read_budget_depends_on_position(load):
    m = load(NAME)
    big = list(range(0, 2_000_000, 2))
    for pos in (0, 1, 7, 100, 5000, len(big) - 1):
        r = m.Reader(big)
        assert m.solve(r, big[pos]) == pos
        assert r.reads <= 2 * math.ceil(math.log2(pos + 2)) + 3


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(46)
    for _ in range(400):
        data = sorted(rng.sample(range(-30, 30), rng.randint(0, 20)))
        target = rng.randint(-35, 35)
        expected = m.brute_force(m.Reader(data), target)
        assert expected == (data.index(target) if target in data else -1)
        assert m.solve(m.Reader(data), target) == expected
        assert m.minimal(m.Reader(data), target) == expected
        assert m.length_first(m.Reader(data), target) == expected
