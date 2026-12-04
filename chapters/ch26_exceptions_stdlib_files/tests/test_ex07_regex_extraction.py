import pytest


def test_parse_line(load):
    m = load("ex07_regex_extraction")
    assert m.parse_line("2026-01-05 09:16:44 ERROR [db] query timeout after 3000ms\n") == {
        "date": "2026-01-05", "time": "09:16:44", "level": "ERROR",
        "component": "db", "message": "query timeout after 3000ms"}
    padded = m.parse_line("2026-01-05 09:15:02 INFO  [auth] login ok")
    assert padded["level"] == "INFO" and padded["message"] == "login ok"
    assert m.parse_line("2026-01-05 09:15:02 INFO  [auth] ")["message"] == ""


@pytest.mark.parametrize("line", [
    "this line is garbage and should be skipped",
    "",
    "2026-1-05 09:15:02 INFO [auth] short date",
    "2026-01-05 09:15:02 info [auth] lowercase level",
    "2026-01-05 09:15:02 INFO auth no brackets",
    "x2026-01-05 09:15:02 INFO [auth] prefix",
])
def test_parse_line_rejects(load, line):
    assert load("ex07_regex_extraction").parse_line(line) is None


def test_split_rung_accepts_garbage(load):
    m = load("ex07_regex_extraction")
    assert m.parse_line_split("this line is garbage and should be skipped")["date"] == "this"


def test_level_counts_on_sample(load):
    m = load("ex07_regex_extraction")
    lines = m.DATA.read_text(encoding="utf-8").splitlines()
    assert m.level_counts(lines) == {"ERROR": 2, "INFO": 3, "WARN": 2}
    assert m.level_counts([]) == {}


def test_extract_emails(load):
    m = load("ex07_regex_extraction")
    assert m.extract_emails("a@x.io, b@y.org; a@x.io") == ["a@x.io", "b@y.org"]
    assert m.extract_emails("user=carol.smith@example.co.uk logout") == ["carol.smith@example.co.uk"]
    assert m.extract_emails("first.last+tag@sub.domain.com") == ["first.last+tag@sub.domain.com"]
    assert m.extract_emails("no at sign; also bad@nodot") == []


def test_durations(load):
    m = load("ex07_regex_extraction")
    assert m.durations_ms(["a 12ms b 3000ms", "none", "x5ms 7 ms 8msx", "9ms"]) == [12, 3000, 9]


@pytest.mark.parametrize("text, expected", [
    ("id=REQ-48213", "id=REQ-***13"),
    ("REQ-1 and REQ-123456", "REQ-1 and REQ-****56"),
    ("REQ-12", "REQ-12"),
    ("no ids here", "no ids here"),
])
def test_mask_request_ids(load, text, expected):
    assert load("ex07_regex_extraction").mask_request_ids(text) == expected
