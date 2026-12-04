import pytest

M = "ex09_fix_the_bug"


@pytest.mark.parametrize("xs, target, expected", [
    ([], 1, -1), ([4], 4, 0), ([4], 5, -1), ([1, 3, 5], 6, -1), ([1, 3, 5], 0, -1),
    ([1, 3, 5, 7], 7, 3), ([1, 3, 5, 7], 1, 0), (list(range(0, 100, 2)), 64, 32),
])
def test_find_index(load, xs, target, expected):
    assert load(M).find_index(xs, target) == expected


def test_add_tag_fresh_and_explicit(load):
    m = load(M)
    assert m.add_tag("a") == ["a"]
    assert m.add_tag("b") == ["b"]
    mine = ["x"]
    assert m.add_tag("y", mine) is mine and mine == ["x", "y"]


@pytest.mark.parametrize("xs, k, expected", [
    ([1, 2, 3, 4], 2, [3, 5, 7]), ([1, 2, 3], 3, [6]), ([5], 1, [5]),
    ([1, 2], 3, []), ([1, 2], 0, []), ([], 1, []), ([3, -1, 4], 1, [3, -1, 4]),
])
def test_window_sums(load, xs, k, expected):
    assert load(M).window_sums(xs, k) == expected


@pytest.mark.parametrize("xs, expected", [
    ([-1, -2, 3], [3]), ([], []), ([-1, -1, -1], []), ([0, -0, 2], [0, 0, 2]), ([1, -1, 2, -2], [1, 2]),
])
def test_drop_negatives_in_place(load, xs, expected):
    out = load(M).drop_negatives(xs)
    assert out == expected and out is xs


@pytest.mark.parametrize("a, b, expected", [
    ("aab", "abb", False), ("listen", "silent", True), ("", "", True), ("a", "aa", False),
    ("Ab", "ba", False),
])
def test_is_anagram(load, a, b, expected):
    assert load(M).is_anagram(a, b) is expected


def test_every_buggy_version_fails_and_every_fix_passes(load):
    m = load(M)
    assert [b.name for b in m.BUGS] == ["find_index", "add_tag", "window_sums",
                                        "drop_negatives", "is_anagram"]
    for bug in m.BUGS:
        assert m.first_failure(bug.buggy, bug.cases) is not None, bug.name
        assert m.first_failure(bug.fixed, bug.cases) is None, bug.name
        assert m.solve(bug.name)


def test_first_failure_reports_crash(load):
    m = load(M)
    args, expected, got = m.first_failure(m.find_index_buggy, [(([1], 2), -1)])
    assert got.startswith("IndexError")
