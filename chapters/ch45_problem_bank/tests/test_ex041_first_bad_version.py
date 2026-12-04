import math
import random

import pytest

NAME = "ex041_first_bad_version"


def test_examples(load):
    m = load(NAME)
    assert m.solve(5, lambda v: v >= 4) == 4
    assert m.solve(1, lambda v: True) == 1
    assert m.solve(3, lambda v: False) == -1


@pytest.mark.parametrize("n, first, expected", [
    (0, None, -1),
    (10, 1, 1),
    (10, 10, 10),
    (10, None, -1),
    (2**31 - 1, 2**31 - 1, 2**31 - 1),
])
def test_edge_cases(load, n, first, expected):
    m = load(NAME)
    assert m.solve(n, m.BuildChecker(first)) == expected
    assert m.minimal(n, m.BuildChecker(first)) == expected


def test_call_budget(load):
    m = load(NAME)
    for n in (1, 2, 3, 100, 10**6, 2**31 - 1):
        for first in (1, n // 2 or 1, n, None):
            checker = m.BuildChecker(first)
            m.solve(n, checker)
            assert checker.calls <= math.ceil(math.log2(n + 1)) + 1


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(41)
    for _ in range(300):
        n = rng.randint(0, 60)
        first = rng.choice([None, rng.randint(1, n)]) if n else None
        expected = m.brute_force(n, m.BuildChecker(first))
        assert m.solve(n, m.BuildChecker(first)) == expected
        assert m.minimal(n, m.BuildChecker(first)) == expected
