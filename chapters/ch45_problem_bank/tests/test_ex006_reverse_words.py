import random

import pytest

NAME = "ex006_reverse_words"


def test_examples(load):
    m = load(NAME)
    assert m.solve("the sky is blue") == "blue is sky the"
    assert m.solve("  hello   world  ") == "world hello"
    assert m.solve("a") == "a"


@pytest.mark.parametrize("s, expected", [
    ("", ""), ("     ", ""), ("hi, there!", "there! hi,"), ("x\ty z", "z x\ty"), ("  a  ", "a"),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def test_does_not_use_split(load):
    m = load(NAME)

    class NoSplit(str):
        def split(self, *a, **k):
            raise AssertionError("split used")

    assert m.solve(NoSplit(" ab  cd ")) == "cd ab"


def test_random_matches_builtin(load):
    m = load(NAME)
    rng = random.Random(6)
    for _ in range(400):
        s = "".join(rng.choice("ab  .") for _ in range(rng.randint(0, 15)))
        expected = m.builtin(s)
        assert m.solve(s) == expected
        assert m.minimal(s) == expected
