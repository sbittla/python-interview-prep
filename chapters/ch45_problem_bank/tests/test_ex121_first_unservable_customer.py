import random

import pytest

NAME = "ex121_first_unservable_customer"


def test_examples(load):
    m = load(NAME)
    assert m.solve([5, 5, 5, 10, 20]) == -1
    assert m.solve([5, 5, 10, 10, 20]) == 4
    assert m.solve([10]) == 0


@pytest.mark.parametrize("bills, expected", [
    ([], -1),
    ([20], 0),
    ([5, 10, 5, 20], -1),          # 20 must use 10 + 5
    ([5, 5, 5, 20, 10], 4),            # 20 took every 5
    ([5, 5, 5, 5, 10, 20, 10, 10], -1),  # 5+5+5 first would fail at index 7
    ([5, 20], 1),
    ([5, 10, 10], 2),
    ([20, 20, 20], 0),
])
def test_edge_cases(load, bills, expected):
    m = load(NAME)
    assert m.solve(bills) == expected
    assert m.minimal(bills) == expected
    assert m.brute_force(bills) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(121)
    for _ in range(500):
        bills = [rng.choice([5, 5, 5, 10, 10, 20]) for _ in range(rng.randint(0, 14))]
        expected = m.brute_force(bills)
        assert m.solve(bills) == expected
        assert m.minimal(bills) == expected
