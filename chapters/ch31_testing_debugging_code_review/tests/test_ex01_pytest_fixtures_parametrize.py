import pytest

M = "ex01_pytest_fixtures_parametrize"


@pytest.mark.parametrize("text, expected", [
    ("45s", 45), ("1h30m", 5400), ("2d 4h 5s", 187205), (" 0s ", 0),
    ("1d1h1m1s", 90061), ("1 h 2 m", 3720), ("100m", 6000),
])
def test_valid(load, text, expected):
    assert load(M).parse_duration(text) == expected


@pytest.mark.parametrize("bad", ["", "   ", "90", "1h30", "5x", "1m1h", "1h1h", "1hXX30m",
                                 "-5s", "1.5h", "h"])
def test_invalid_raises_value_error(load, bad):
    with pytest.raises(ValueError):
        load(M).parse_duration(bad)


@pytest.mark.parametrize("bad", [90, None, b"1h"])
def test_non_string_raises_type_error(load, bad):
    with pytest.raises(TypeError):
        load(M).parse_duration(bad)


def test_error_message_points_at_position(load):
    with pytest.raises(ValueError, match="position 2"):
        load(M).parse_duration("1hzz")


def test_solve_alias(load):
    assert load(M).solve("1m1s") == 61
