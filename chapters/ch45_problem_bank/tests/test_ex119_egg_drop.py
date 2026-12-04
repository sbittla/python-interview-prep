import pytest

NAME = "ex119_egg_drop"


def test_examples(load):
    m = load(NAME)
    assert m.solve(1, 2) == 2
    assert m.solve(2, 6) == 3
    assert m.solve(3, 14) == 4


@pytest.mark.parametrize("e, f, expected", [
    (5, 0, 0), (1, 50, 50), (2, 100, 14), (2, 36, 8), (100, 10_000, 14), (64, 10**18, 60),
])
def test_edge_cases(load, e, f, expected):
    m = load(NAME)
    assert m.solve(e, f) == expected
    assert m.minimal(e, f) == expected


def test_matches_brute_force_small(load):
    m = load(NAME)
    for e in (1, 2, 3):
        for f in range(0, 10):
            assert m.brute_force(e, f) == m.solve(e, f)


def test_matches_dp_rungs(load):
    m = load(NAME)
    for e in (1, 2, 3, 4):
        for f in (0, 1, 2, 7, 20, 45):
            expected = m.tabulated(e, f)
            assert m.memoised(e, f) == expected
            assert m.solve(e, f) == expected
            assert m.minimal(e, f) == expected
