import types

import pytest

LINE = "2024-03-01T10:00:01 INFO GET /a 200 12"


def rec(level="INFO", ms=10, path="/a", status=200):
    return {"ts": "t", "level": level, "method": "GET", "path": path, "status": status, "ms": ms}


def test_parse_example(load):
    m = load("ex07_log_pipeline")
    assert list(m.parse_records([LINE, "junk"])) == [{
        "ts": "2024-03-01T10:00:01", "level": "INFO", "method": "GET", "path": "/a",
        "status": 200, "ms": 12}]


@pytest.mark.parametrize("bad", [
    "", "# comment", "   ", "too few fields 200",
    "2024 INFO GET /a 200 12 extra",
    "2024 INFO GET /a abc 12",
    "2024 INFO GET /a 200 -5",
    "2024 INFO GET /a 200 \u00b2",          # isdigit() is True, int() would raise
])
def test_parse_skips_malformed(load, bad):
    m = load("ex07_log_pipeline")
    assert list(m.parse_records([bad])) == []


def test_stages_are_lazy(load):
    m = load("ex07_log_pipeline")
    pulled = []

    def lines():
        for line in [LINE, LINE, LINE]:
            pulled.append(line)
            yield line

    recs = m.parse_records(lines())
    assert isinstance(recs, types.GeneratorType) and pulled == []
    next(m.only_level(recs, "INFO"))
    assert len(pulled) == 1


def test_filters_and_counts(load):
    m = load("ex07_log_pipeline")
    data = [rec("INFO", 5), rec("ERROR", 1500, "/p", 500), rec("WARN", 2, "/q", 429),
            rec("ERROR", 999, "/p", 503)]
    assert [r["ms"] for r in m.only_level(data, "ERROR", "WARN")] == [1500, 2, 999]
    assert list(m.only_level(data)) == []
    assert [r["ms"] for r in m.slow(data, 999)] == [1500, 999]
    assert m.count_by(data, "level") == {"ERROR": 2, "INFO": 1, "WARN": 1}
    assert list(m.count_by(data, "level")) == ["ERROR", "INFO", "WARN"]   # count desc, then key
    assert m.count_by([], "level") == {}


def test_percentile(load):
    m = load("ex07_log_pipeline")
    data = [rec(ms=v) for v in (40, 10, 30, 20)]
    assert [m.p_latency(data, p) for p in (25, 50, 51, 100)] == [10, 20, 30, 40]
    assert m.p_latency([rec(ms=7)], 99) == 7
    with pytest.raises(ValueError):
        m.p_latency([], 50)
    for bad in (0, -1, 101):
        with pytest.raises(ValueError):
            m.p_latency(data, bad)


def test_real_log_file(load):
    m = load("ex07_log_pipeline")
    recs = list(m.parse_records(m.read_lines(m.LOG)))
    assert len(recs) == 23
    assert m.count_by(recs, "level") == {"INFO": 16, "ERROR": 4, "WARN": 3}
    assert m.p_latency(recs, 50) == 19


def test_read_lines_closes_file_on_close(load):
    m = load("ex07_log_pipeline")
    gen = m.read_lines(m.LOG)
    next(gen)
    f = gen.gi_frame.f_locals["f"]
    assert not f.closed
    gen.close()
    assert f.closed
