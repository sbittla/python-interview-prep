import random

import pytest

NAME = "ex028_long_pressed_keys"


def test_examples(load):
    m = load(NAME)
    assert m.solve("alex", "aaleex") is True
    assert m.solve("saeed", "ssaaedd") is False
    assert m.solve("alex", "alexxr") is False


@pytest.mark.parametrize("name, typed, expected", [
    ("a", "a", True),
    ("alex", "alexxx", True),
    ("leelee", "lleeelee", True),
    ("leelee", "lelee", False),
    ("alex", "xalex", False),
    ("abc", "ab", False),
    ("ab", "aab", True),
    ("ab", "abb" + "a", False),
])
def test_edge_cases(load, name, typed, expected):
    m = load(NAME)
    assert m.solve(name, typed) is expected
    assert m.minimal(name, typed) is expected
    assert m.run_length(name, typed) is expected


def test_long_input(load):
    m = load(NAME)
    name = "ab" * 25_000
    typed = "aab" * 25_000 + "b"
    assert m.solve(name, typed) is True


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(28)
    for _ in range(500):
        name = "".join(rng.choice("ab") for _ in range(rng.randint(1, 6)))
        if rng.random() < 0.5:                      # build a valid long-pressed version
            typed = "".join(ch * rng.randint(1, 3) for ch in name)
            if rng.random() < 0.5:                  # then maybe corrupt it
                pos = rng.randint(0, len(typed))
                typed = typed[:pos] + rng.choice("abc") + typed[pos:]
        else:
            typed = "".join(rng.choice("ab") for _ in range(rng.randint(1, 9)))
        expected = m.brute_force(name, typed)
        assert m.solve(name, typed) == expected
        assert m.minimal(name, typed) == expected
        assert m.run_length(name, typed) == expected
