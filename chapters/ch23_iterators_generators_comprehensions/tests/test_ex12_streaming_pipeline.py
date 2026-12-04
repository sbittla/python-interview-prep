import pytest


def test_example_and_laziness(load):
    m = load("ex12_streaming_pipeline")
    src = m.Stream(range(10))
    sq = src.map(lambda x: x * x)
    odd = sq.filter(lambda x: x % 2)
    first3 = odd.take(3)
    assert (src.emitted, sq.emitted, odd.emitted) == (0, 0, 0)
    assert first3.to_list() == [1, 9, 25]
    assert (src.emitted, sq.emitted, odd.emitted, first3.emitted) == (6, 6, 3, 3)


def test_stages_return_new_streams(load):
    m = load("ex12_streaming_pipeline")
    s = m.Stream([1, 2])
    for stage in (s.map(str), s.filter(bool), s.take(1), s.batch(2), s.window(2)):
        assert isinstance(stage, m.Stream) and stage is not s


@pytest.mark.parametrize("data, n, expected", [
    ("abcdefg", 3, [["a", "b", "c"], ["d", "e", "f"], ["g"]]),
    ([], 2, []),
    ([1, 2], 5, [[1, 2]]),
])
def test_batch(load, data, n, expected):
    m = load("ex12_streaming_pipeline")
    assert m.Stream(data).batch(n).to_list() == expected


@pytest.mark.parametrize("data, n, expected", [
    ([1, 2, 3, 4], 3, [(1, 2, 3), (2, 3, 4)]),
    ([1, 2], 3, []),
    ("ab", 1, [("a",), ("b",)]),
])
def test_window(load, data, n, expected):
    m = load("ex12_streaming_pipeline")
    assert m.Stream(data).window(n).to_list() == expected


def test_terminals(load):
    m = load("ex12_streaming_pipeline")
    assert m.Stream(range(100)).filter(lambda x: x % 7 == 0).count() == 15
    assert m.Stream([]).count() == 0
    assert m.Stream(["bb", "a", "cc", "d"]).group_count(len) == {1: 2, 2: 2}
    assert list(m.Stream("cab").group_count(str.upper)) == ["A", "B", "C"]
    assert m.Stream(range(5)).take(0).to_list() == []


def test_take_on_infinite_source(load):
    from itertools import count
    m = load("ex12_streaming_pipeline")
    assert m.Stream(count()).map(lambda x: -x).take(3).to_list() == [0, -1, -2]


def test_parse(load):
    m = load("ex12_streaming_pipeline")
    assert m.parse("2024-03-01T10:02:33 ERROR GET /api/orders 503 2500") == {
        "minute": "10:02", "level": "ERROR", "path": "/api/orders", "ms": 2500}
    for bad in ("", "# comment", "corrupted line", "2024 INFO GET /a 200 \u00b2"):
        assert m.parse(bad) is None


def test_log_file(load):
    m = load("ex12_streaming_pipeline")
    assert m.per_minute() == {"10:00": (8, 2), "10:01": (7, 1), "10:02": (8, 1)}
    assert m.log_records().group_count(lambda r: r["level"]) == {
        "ERROR": 4, "INFO": 16, "WARN": 3}


def test_per_minute_tmp_file(load, tmp_path):
    m = load("ex12_streaming_pipeline")
    log = tmp_path / "x.log"
    log.write_text("# header\n\n"
                   "2024-01-01T09:59:59 ERROR GET /a 500 9\n"
                   "garbage\n"
                   "2024-01-01T10:00:00 INFO GET /a 200 1\n", encoding="utf-8")
    assert m.per_minute(log) == {"09:59": (1, 1), "10:00": (1, 0)}
