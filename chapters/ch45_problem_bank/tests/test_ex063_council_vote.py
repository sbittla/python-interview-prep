import random

import pytest

NAME = "ex063_council_vote"


def test_examples(load):
    m = load(NAME)
    assert m.solve("AB") == "A"
    assert m.solve("ABB") == "B"
    assert m.solve("BAAB") == "B"


@pytest.mark.parametrize("seats, expected", [
    ("A", "A"), ("BBB", "B"), ("ABBAA", "A"), ("AB" * 3, "A"), ("BA" * 3, "B"),
])
def test_edge_cases(load, seats, expected):
    m = load(NAME)
    assert m.solve(seats) == expected
    assert m.minimal(seats) == expected
    assert m.brute_force(seats) == expected


def test_minority_can_win(load):
    m = load(NAME)
    # Two Bs act before three As and win.
    assert m.solve("BBAAA") == "B"


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(63)
    for _ in range(1500):
        seats = "".join(rng.choice("AB") for _ in range(rng.randint(1, 14)))
        expected = m.brute_force(seats)
        assert m.solve(seats) == expected
        assert m.minimal(seats) == expected
