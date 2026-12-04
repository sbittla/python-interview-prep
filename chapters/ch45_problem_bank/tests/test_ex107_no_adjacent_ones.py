import pytest

NAME = "ex107_no_adjacent_ones"


def test_examples(load):
    m = load(NAME)
    assert m.solve(1) == 2
    assert m.solve(3) == 5
    assert m.solve(0) == 1


@pytest.mark.parametrize("n, expected", [(2, 3), (4, 8), (10, 144), (20, 17711)])
def test_fibonacci_values(load, n, expected):
    m = load(NAME)
    assert m.solve(n) == expected
    assert m.minimal(n) == expected


def test_large_n_exact(load):
    m = load(NAME)
    a, b = 0, 1  # Fibonacci(0), Fibonacci(1)
    for _ in range(10_002):
        a, b = b, a + b
    assert m.solve(10_000) == a  # Fibonacci(n + 2)


def test_all_rungs_agree(load):
    m = load(NAME)
    for n in range(0, 15):
        assert m.brute_force(n) == m.memoised(n) == m.tabulated(n) == m.solve(n) == m.minimal(n)
    for n in range(15, 200):
        assert m.memoised(n) == m.tabulated(n) == m.solve(n) == m.minimal(n)
