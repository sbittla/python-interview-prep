import pytest

BOARD = ["ABCE", "SFCS", "ADEE"]


@pytest.mark.parametrize("word, expected", [
    ("ABCCED", True), ("SEE", True), ("ABCB", False), ("A", True), ("Z", False),
    ("ESCCBA", True), ("ABCESEEDAS", True), ("SFCSECB", True), ("ABCF", False),
])
def test_examples(load, word, expected):
    m = load("ex10_word_search")
    board = [list(r) for r in BOARD]
    assert m.solve(board, word) is expected
    assert board == [list(r) for r in BOARD]          # board restored
    assert m.brute_force([list(r) for r in BOARD], word) is expected


def test_cell_reuse_not_allowed(load):
    m = load("ex10_word_search")
    assert m.solve([["A", "B"]], "ABA") is False


def test_random_grids_against_brute_force(load):
    import random
    m = load("ex10_word_search")
    rng = random.Random(10)
    for _ in range(150):
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        board = [[rng.choice("AB") for _ in range(cols)] for _ in range(rows)]
        word = "".join(rng.choice("ABC") for _ in range(rng.randint(1, 7)))
        copy = [r[:] for r in board]
        assert m.solve(board, word) is m.brute_force(copy, word), (board, word)
        assert board == copy                           # restored after every search


def test_reversed_search_still_correct(load):
    m = load("ex10_word_search")
    grid = [["A"] * 3 for _ in range(3)]
    grid[2][2] = "B"
    assert m.solve([r[:] for r in grid], "AAAAB") is True
    assert m.solve([r[:] for r in grid], "AAAAAAAAAB") is False   # needs 10 cells, only 9
