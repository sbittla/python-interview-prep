import random

import pytest

NAME = "ex083_capture_enclosed_regions"


def test_examples(load):
    m = load(NAME)
    assert m.solve(["XXXX", "XOOX", "XXOX", "XOXX"]) == ["XXXX", "XXXX", "XXXX", "XOXX"]
    assert m.solve(["O"]) == ["O"]
    assert m.solve([]) == []


@pytest.mark.parametrize(
    "board, expected",
    [
        (["XXXXX", "XOXOX", "XXXXX"], ["XXXXX", "XXXXX", "XXXXX"]),
        (["OOO", "OXO", "OOO"], ["OOO", "OXO", "OOO"]),
        (["XO", "OX"], ["XO", "OX"]),
        (["XXX", "XOX", "XOX"], ["XXX", "XOX", "XOX"]),
        (["XXXX", "XOOX", "XOOX", "XXXX"], ["XXXX"] * 4),
    ],
)
def test_edge_cases(load, board, expected):
    m = load(NAME)
    assert m.solve(board) == expected
    assert m.minimal(board) == expected


def test_input_not_mutated(load):
    m = load(NAME)
    board = ["XXX", "XOX", "XXX"]
    m.solve(board)
    assert board == ["XXX", "XOX", "XXX"]


def test_large_open_board(load):
    m = load(NAME)
    board = ["O" * 200] * 200
    assert m.solve(board) == board


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(83)
    for _ in range(300):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        board = ["".join(rng.choice("XO") for _ in range(cols)) for _ in range(rows)]
        expected = m.brute_force(board)
        assert m.solve(board) == expected
        assert m.minimal(board) == expected
