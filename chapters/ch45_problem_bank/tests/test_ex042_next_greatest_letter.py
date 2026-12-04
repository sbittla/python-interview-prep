import random

import pytest

NAME = "ex042_next_greatest_letter"


def test_examples(load):
    m = load(NAME)
    assert m.solve(["c", "f", "j"], "a") == "c"
    assert m.solve(["c", "f", "j"], "c") == "f"
    assert m.solve(["c", "f", "j"], "z") == "c"


@pytest.mark.parametrize("letters, target, expected", [
    (["c", "f", "j"], "j", "c"),
    (["e", "e", "e", "n", "n"], "e", "n"),
    (["x", "x"], "x", "x"),
    (["a"], "a", "a"),
    (["a", "b"], "a", "b"),
])
def test_edge_cases(load, letters, target, expected):
    m = load(NAME)
    assert m.solve(letters, target) == expected
    assert m.minimal(letters, target) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(42)
    for _ in range(400):
        letters = sorted(rng.choice("abcdefgh") for _ in range(rng.randint(1, 10)))
        target = rng.choice("abcdefghi")
        expected = m.brute_force(letters, target)
        assert m.solve(letters, target) == expected
        assert m.minimal(letters, target) == expected
