import random

import pytest

NAME = "ex101_kth_symbol_in_grammar"


def test_examples(load):
    m = load(NAME)
    assert m.solve(1, 1) == 0
    assert m.solve(3, 2) == 1
    assert m.solve(4, 5) == 1


def test_rows_match_rewriting(load):
    m = load(NAME)
    row = "0"
    for n in range(1, 11):
        assert "".join(str(m.solve(n, k)) for k in range(1, len(row) + 1)) == row
        row = "".join("01" if c == "0" else "10" for c in row)


@pytest.mark.parametrize("n, k", [(0, 1), (3, 0), (3, 5), (1, 2)])
def test_out_of_range(load, n, k):
    m = load(NAME)
    with pytest.raises(ValueError):
        m.solve(n, k)


def test_huge_row(load):
    m = load(NAME)
    assert m.solve(60, 1) == 0
    assert m.solve(60, 2 ** 59) == 1  # popcount(2^59 - 1) = 59, odd


def test_random_matches_other_rungs(load):
    m = load(NAME)
    rng = random.Random(101)
    for _ in range(300):
        n = rng.randint(1, 12)
        k = rng.randint(1, 2 ** (n - 1))
        expected = m.brute_force(n, k)
        assert m.recursive(n, k) == expected
        assert m.solve(n, k) == expected
        assert m.minimal(n, k) == expected
