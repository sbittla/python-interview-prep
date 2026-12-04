from datetime import date

import pytest


@pytest.mark.parametrize("start, n, expected", [
    (date(2026, 1, 9), 1, date(2026, 1, 12)),     # Fri -> Mon
    (date(2026, 1, 9), 5, date(2026, 1, 16)),
    (date(2026, 1, 10), 0, date(2026, 1, 10)),    # Sat + 0 stays Sat
    (date(2026, 1, 10), 1, date(2026, 1, 12)),    # Sat + 1 -> Mon
    (date(2026, 1, 11), 5, date(2026, 1, 16)),    # Sun + 5 -> Fri
    (date(2026, 1, 7), 12, date(2026, 1, 23)),
    (date(2026, 12, 31), 1, date(2027, 1, 1)),    # year boundary (holidays out of scope)
])
def test_add_business_days(load, start, n, expected):
    m = load("ex08_datetime_zoneinfo")
    assert m.add_business_days(start, n) == expected
    assert m.add_business_days_loop(start, n) == expected


def test_fast_matches_loop_exhaustively(load):
    m = load("ex08_datetime_zoneinfo")
    for day in range(1, 22):                       # three full weeks of start days
        for n in range(0, 40):
            start = date(2026, 3, day)
            assert m.add_business_days(start, n) == m.add_business_days_loop(start, n)


def test_add_business_days_large_and_negative(load):
    m = load("ex08_datetime_zoneinfo")
    assert m.add_business_days(date(2026, 1, 5), 5 * 52) == date(2027, 1, 4)
    with pytest.raises(ValueError):
        m.add_business_days(date(2026, 1, 5), -1)


@pytest.mark.parametrize("seconds, text", [
    (0, "0d 00h 00m 00s"), (59, "0d 00h 00m 59s"), (3600, "0d 01h 00m 00s"),
    (86_399, "0d 23h 59m 59s"), (93_784, "1d 02h 03m 04s"), (10 * 86_400, "10d 00h 00m 00s"),
])
def test_format_duration(load, seconds, text):
    assert load("ex08_datetime_zoneinfo").format_duration(seconds) == text


def test_to_utc(load):
    m = load("ex08_datetime_zoneinfo")
    assert m.to_utc("2026-07-01T09:00:00", -4) == "2026-07-01T13:00:00+00:00"
    assert m.to_utc("2026-07-01T09:00:00", 5.5) == "2026-07-01T03:30:00+00:00"
    assert m.to_utc("2026-01-01T01:00:00", 3) == "2025-12-31T22:00:00+00:00"   # day/year change


@pytest.mark.parametrize("a, b, minutes", [
    ("2026-07-01T09:00:00+02:00", "2026-07-01T09:30:00+00:00", 150),
    ("2026-07-01T09:30:00+00:00", "2026-07-01T09:00:00+02:00", -150),
    ("2026-07-01T09:00:00+00:00", "2026-07-01T09:00:59+00:00", 0),
    ("2026-07-01T09:00:59+00:00", "2026-07-01T09:00:00+00:00", 0),       # truncates toward zero
    ("2026-07-01T09:00:00+00:00", "2026-07-01T08:58:30+00:00", -1),
])
def test_minutes_between(load, a, b, minutes):
    assert load("ex08_datetime_zoneinfo").minutes_between(a, b) == minutes


def test_minutes_between_rejects_naive(load):
    m = load("ex08_datetime_zoneinfo")
    with pytest.raises(ValueError):
        m.minutes_between("2026-07-01T09:00:00", "2026-07-01T10:00:00+00:00")


def test_wall_clock_after_dst(load):
    m = load("ex08_datetime_zoneinfo")
    zoneinfo = pytest.importorskip("zoneinfo")
    try:
        zoneinfo.ZoneInfo("America/New_York")
    except zoneinfo.ZoneInfoNotFoundError:
        pytest.skip("no time-zone database (pip install tzdata)")
    # spring forward 2026-03-08 02:00 -> 03:00 in New York
    assert m.wall_clock_after("2026-03-08T01:30:00", "America/New_York", 1) == \
        "2026-03-08T03:30:00-04:00"
    # fall back 2026-11-01 02:00 -> 01:00: one elapsed hour shows the same wall time again
    assert m.wall_clock_after("2026-11-01T00:30:00", "America/New_York", 1) == \
        "2026-11-01T01:30:00-04:00"
    assert m.wall_clock_after("2026-11-01T01:30:00", "America/New_York", 1) == \
        "2026-11-01T01:30:00-05:00"
    assert m.wall_clock_after("2026-03-08T01:30:00", "Asia/Kolkata", 24) == \
        "2026-03-09T01:30:00+05:30"
