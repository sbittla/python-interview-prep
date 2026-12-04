import random

import pytest

NAME = "ex129_spreadsheet_column_labels"


def test_examples(load):
    m = load(NAME)
    assert [m.solve(n) for n in (1, 26, 27, 52, 702, 703)] == ["A", "Z", "AA", "AZ", "ZZ", "AAA"]
    assert m.label_to_number("AB") == 28


@pytest.mark.parametrize("n, label", [
    (1, "A"),
    (26, "Z"),
    (676, "YZ"),
    (18278, "ZZZ"),
    (2**31 - 1, "FXSHRXW"),
])
def test_edge_cases(load, n, label):
    m = load(NAME)
    assert m.solve(n) == label
    assert m.minimal(n) == label
    assert m.label_to_number(label) == n


def test_brute_force_prefix(load):
    m = load(NAME)
    for n in range(1, 800):
        expected = m.brute_force(n)
        assert m.solve(n) == expected
        assert m.minimal(n) == expected


def test_random_round_trip(load):
    m = load(NAME)
    rng = random.Random(129)
    for _ in range(1000):
        n = rng.randint(1, 2**31 - 1)
        assert m.label_to_number(m.solve(n)) == n
        assert m.minimal(n) == m.solve(n)
