import pytest

M = "ex02_test_case_design"


@pytest.mark.parametrize("items, size, expected", [
    ([1, 2, 3, 4, 5], 2, [[1, 2], [3, 4], [5]]),
    ([], 3, []),
    ([7], 1, [[7]]),
    ([1, 2], 5, [[1, 2]]),
    ("abc", 2, [["a", "b"], ["c"]]),
    (range(5), 5, [[0, 1, 2, 3, 4]]),
])
def test_chunk(load, items, size, expected):
    assert load(M).chunk(items, size) == expected


@pytest.mark.parametrize("size, error", [(0, ValueError), (-3, ValueError), (2.0, TypeError),
                                         (True, TypeError), ("2", TypeError)])
def test_chunk_errors(load, size, error):
    with pytest.raises(error):
        load(M).chunk([1, 2, 3], size)


def test_input_not_mutated(load):
    data = [1, 2, 3]
    load(M).chunk(data, 2)
    assert data == [1, 2, 3]


def test_tables_have_all_three_categories(load):
    m = load(M)
    assert m.HAPPY and m.EDGE and m.ERROR
    assert all(isinstance(row[3], type) for row in m.ERROR)


def test_case_passes_detects_wrong_result_and_wrong_exception(load):
    m = load(M)
    assert m.case_passes(m.chunk, [1, 2], 1, [[1], [2]])
    assert not m.case_passes(m.chunk, [1, 2], 1, [[1, 2]])
    assert m.case_passes(m.chunk, [1], 0, ValueError)
    assert not m.case_passes(m.chunk, [1], 0, TypeError)
    assert not m.case_passes(lambda items, size: [[1]], [1], 0, ValueError)


def test_every_mutant_killed_and_happy_path_alone_is_weak(load):
    report = load(M).mutation_report()
    assert all(report.values())
    assert report["short_input_shortcut"] == ["edge"]
    assert sum("happy" in cats for cats in report.values()) < len(report)
