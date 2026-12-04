import pytest

NAME = "ex103_divisible_arrangements"

KNOWN = [1, 1, 2, 3, 8, 10, 36, 41, 132, 250, 700, 750, 4010, 4237, 10680, 24679]


def test_examples(load):
    m = load(NAME)
    assert m.solve(1) == 1
    assert m.solve(2) == 2
    assert m.solve(3) == 3


@pytest.mark.parametrize("n", range(16))
def test_known_values(load, n):
    m = load(NAME)
    assert m.solve(n) == KNOWN[n]
    assert m.minimal(n) == KNOWN[n]


def test_matches_brute_force_and_backtracking(load):
    m = load(NAME)
    for n in range(0, 8):
        assert m.brute_force(n) == m.solve(n)
    for n in range(0, 11):
        assert m.backtracking(n) == m.solve(n)
