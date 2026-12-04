import pytest


def test_rows_independent(load):
    g = load("ex03_grid_rows").solve(3, 2, 0)
    g[0][0] = 9
    assert g == [[9, 0], [0, 0], [0, 0]]
    assert len({id(r) for r in g}) == 3


@pytest.mark.parametrize("rows, cols, fill, expected", [
    (0, 5, 0, []),
    (2, 0, 0, [[], []]),
    (1, 3, ".", [[".", ".", "."]]),
    (2, 2, None, [[None, None], [None, None]]),
])
def test_shapes(load, rows, cols, fill, expected):
    assert load("ex03_grid_rows").solve(rows, cols, fill) == expected


def test_buggy_rows_alias(load):
    g = load("ex03_grid_rows").buggy_make_grid(3, 2)
    g[0][0] = 9
    assert g == [[9, 0]] * 3 and len({id(r) for r in g}) == 1
