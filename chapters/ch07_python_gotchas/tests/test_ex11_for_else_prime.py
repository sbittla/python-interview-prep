import pytest

PRIMES_UNDER_50 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def test_primes_under_50(load):
    m = load("ex11_for_else_prime")
    assert [n for n in range(50) if m.is_prime(n)] == PRIMES_UNDER_50


@pytest.mark.parametrize("n, expected", [(-7, False), (0, False), (1, False), (2, True),
                                         (9, False), (25, False), (97, True), (7919, True),
                                         (7917, False)])
def test_is_prime_edges(load, n, expected):
    assert load("ex11_for_else_prime").is_prime(n) is expected


@pytest.mark.parametrize("n, expected", [(91, 7), (97, None), (3, None), (4, 2),
                                         (49, 7), (15, 3)])
def test_first_divisor(load, n, expected):
    assert load("ex11_for_else_prime").first_divisor(n) == expected


def test_buggy_calls_odd_composites_prime(load):
    m = load("ex11_for_else_prime")
    assert m.buggy_is_prime(9) and m.buggy_is_prime(15)
