import random

import pytest

NAME = "ex128_reverse_bits"


def test_examples(load):
    m = load(NAME)
    assert m.solve(0b1011) == 3489660928
    assert m.solve(1) == 2**31
    assert m.solve(0) == 0


@pytest.mark.parametrize("n, expected", [
    (2**32 - 1, 2**32 - 1),
    (2**31, 1),
    (43261596, 964176192),
    (0xFFFF0000, 0x0000FFFF),
])
def test_edge_cases(load, n, expected):
    m = load(NAME)
    assert m.solve(n) == expected
    assert m.minimal(n) == expected
    assert m.loop(n) == expected
    assert m.brute_force(n) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(128)
    for _ in range(2000):
        n = rng.getrandbits(32)
        expected = m.brute_force(n)
        assert m.solve(n) == expected
        assert m.minimal(n) == expected
        assert m.loop(n) == expected
        assert m.solve(expected) == n
