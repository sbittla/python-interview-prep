import random

import pytest

NAME = "ex062_remove_k_digits"


def test_examples(load):
    m = load(NAME)
    assert m.solve("1432219", 3) == "1219"
    assert m.solve("10200", 1) == "200"
    assert m.solve("10", 2) == "0"


@pytest.mark.parametrize("num, k, expected", [
    ("12345", 2, "123"),
    ("1111", 2, "11"),
    ("9", 0, "9"),
    ("9", 1, "0"),
    ("100200", 1, "200"),
    ("54321", 3, "21"),
    ("0", 0, "0"),
])
def test_edge_cases(load, num, k, expected):
    m = load(NAME)
    assert m.solve(num, k) == expected
    assert m.minimal(num, k) == expected
    assert m.greedy_one_at_a_time(num, k) == expected


def test_large_input(load):
    m = load(NAME)
    big = "9" * 50_000 + "1" * 50_000
    assert m.solve(big, 50_000) == "1" * 50_000


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(62)
    for _ in range(600):
        n = rng.randint(1, 9)
        num = str(rng.randint(1, 9)) + "".join(rng.choice("0123") for _ in range(n - 1))
        k = rng.randint(0, n)
        expected = m.brute_force(num, k)
        assert m.solve(num, k) == expected
        assert m.minimal(num, k) == expected
        assert m.greedy_one_at_a_time(num, k) == expected
