import random

import pytest

NAME = "ex012_string_to_integer"


def test_examples(load):
    m = load(NAME)
    assert m.solve("42") == 42
    assert m.solve("   -0042abc") == -42
    assert m.solve("91283472332") == 2**31 - 1
    assert m.solve("words 987") == 0


@pytest.mark.parametrize("s, expected", [
    ("", 0), ("+-12", 0), ("-+12", 0), ("  +", 0), ("-", 0), (" - 5", 0), ("\t7", 0),
    ("-2147483648", -2**31), ("-2147483649", -2**31), ("2147483647", 2**31 - 1),
    ("2147483648", 2**31 - 1), ("٣4", 0), ("4²", 4), ("  +0 12", 0), ("+15x", 15),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def test_long_leading_zeros_and_long_digits(load):
    m = load(NAME)
    assert m.solve("0" * 100_000 + "7") == 7
    assert m.solve("9" * 100_000) == 2**31 - 1


def test_random_matches_accumulate(load):
    m = load(NAME)
    rng = random.Random(12)
    alphabet = " +-0123456789a"
    for _ in range(1000):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 14)))
        expected = m.accumulate_then_clamp(s)
        assert m.solve(s) == expected
        assert m.minimal(s) == expected
