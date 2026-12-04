import pytest


@pytest.mark.parametrize("nums, expected", [
    ([2, 4, 6, 1], [1]),
    ([1, 3, 5], [1, 3, 5]),
    ([2, 4], []),
    ([], []),
    ([2, 2, 3, 2, 3], [3, 3]),
    ([-2, -3, 0], [-3]),
])
def test_remove_evens(load, nums, expected):
    out = load("ex09_mutate_while_iterating").remove_evens(nums)
    assert out == expected and out is nums          # in place, same object


@pytest.mark.parametrize("counts, expected", [
    ({"a": 0, "b": 2, "c": 0}, {"b": 2}),
    ({"a": 0}, {}),
    ({}, {}),
    ({"x": -1, "y": 0}, {"x": -1}),
])
def test_drop_zero_counts(load, counts, expected):
    out = load("ex09_mutate_while_iterating").drop_zero_counts(counts)
    assert out == expected and out is counts


def test_buggy_versions(load):
    m = load("ex09_mutate_while_iterating")
    assert m.buggy_remove_evens([2, 4, 6, 1]) == [4, 1]      # 4 was skipped
    with pytest.raises(RuntimeError):
        m.buggy_drop_zero_counts({"a": 0, "b": 2})
