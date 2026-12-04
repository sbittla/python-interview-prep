import random

NAME = "ex020_valid_sudoku"


def test_examples(load):
    m = load(NAME)
    assert m.solve(m.EXAMPLE_VALID) is True
    assert m.solve(m.EXAMPLE_INVALID) is False
    assert m.first_conflict(m.EXAMPLE_INVALID) == (3, 0)


def test_edge_cases(load):
    m = load(NAME)
    empty = ["." * 9] * 9
    box_only = ["1........", "..1......"] + ["." * 9] * 7
    # boxes (0,1) and (1,0) would merge under the wrong formula r//3 + c//3
    wrong_formula_trap = ["...1....."] + ["." * 9] * 2 + ["1........"] + ["." * 9] * 5
    col_only = ["7........"] + ["." * 9] * 7 + ["7........"]
    assert m.solve(empty) and m.minimal(empty)
    assert not m.solve(box_only) and not m.minimal(box_only)
    assert m.first_conflict(box_only) == (1, 2)
    assert m.solve(wrong_formula_trap) and m.minimal(wrong_formula_trap)
    assert not m.solve(col_only) and m.first_conflict(col_only) == (8, 0)


def test_random_matches_three_sweeps(load):
    m = load(NAME)
    rng = random.Random(20)
    for _ in range(500):
        grid = [["."] * 9 for _ in range(9)]
        for _ in range(rng.randint(0, 14)):
            grid[rng.randrange(9)][rng.randrange(9)] = str(rng.randint(1, 9))
        board = ["".join(row) for row in grid]
        expected = m.three_sweeps(board)
        assert m.solve(board) == expected
        assert m.minimal(board) == expected
