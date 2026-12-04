import random

import pytest

NAME = "ex099_keypad_letter_combinations"


def test_examples(load):
    m = load(NAME)
    assert m.solve("23") == ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]
    assert m.solve("7") == ["p", "q", "r", "s"]
    assert m.solve("") == []


@pytest.mark.parametrize("digits, count", [("9", 4), ("79", 16), ("222", 27), ("2345678", 2916)])
def test_counts_include_four_letter_keys(load, digits, count):
    m = load(NAME)
    res = m.solve(digits)
    assert len(res) == count and len(set(res)) == count


@pytest.mark.parametrize("bad", ["0", "1", "21", "2a"])
def test_invalid_digits_raise(load, bad):
    m = load(NAME)
    with pytest.raises(ValueError):
        m.solve(bad)


def test_random_matches_other_rungs(load):
    m = load(NAME)
    rng = random.Random(99)
    for _ in range(100):
        digits = "".join(rng.choice("23456789") for _ in range(rng.randint(0, 5)))
        expected = m.iterative_expansion(digits)
        assert m.solve(digits) == expected
        assert m.minimal(digits) == expected
