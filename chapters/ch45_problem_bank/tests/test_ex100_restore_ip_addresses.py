import random

import pytest

NAME = "ex100_restore_ip_addresses"


def test_examples(load):
    m = load(NAME)
    assert m.solve("25525511135") == ["255.255.11.135", "255.255.111.35"]
    assert m.solve("0000") == ["0.0.0.0"]
    assert m.solve("101023") == ["1.0.10.23", "1.0.102.3", "10.1.0.23", "10.10.2.3", "101.0.2.3"]


@pytest.mark.parametrize("s, expected", [
    ("", []), ("123", []), ("1234567890123", []), ("1111", ["1.1.1.1"]),
    ("010010", ["0.10.0.10", "0.100.1.0"]), ("256256256256", []), ("255255255255", ["255.255.255.255"]),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(100)
    for _ in range(300):
        s = "".join(rng.choice("0012589") for _ in range(rng.randint(0, 13)))
        expected = m.brute_force(s)
        assert m.solve(s) == expected
        assert m.minimal(s) == expected
