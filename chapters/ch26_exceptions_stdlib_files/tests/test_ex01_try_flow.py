import pytest


@pytest.mark.parametrize("value, divisor, expected", [
    (10, 2, ["try", "else", "finally", "result=5.0"]),
    (10, 0, ["try", "except ZeroDivisionError", "finally", "result=None"]),
    (10, "2", ["try", "except TypeError", "finally", "result=None"]),
    (0, 5, ["try", "else", "finally", "result=0.0"]),
])
def test_run_steps_order(load, value, divisor, expected):
    assert load("ex01_try_flow").run_steps(value, divisor) == expected


def test_run_steps_lets_unexpected_errors_escape(load):
    m = load("ex01_try_flow")

    class Weird:
        def __rtruediv__(self, other):
            raise KeyError("not ours")

    with pytest.raises(KeyError):          # only ZeroDivisionError/TypeError are handled
        m.run_steps(1, Weird())


@pytest.mark.parametrize("text, expected", [
    ("42", 42), ("-7", -7), (" 8 ", 8), ("3.5", -1), ("", -1), (None, -1), ("1e3", -1),
])
def test_parse_int_or_default(load, text, expected):
    assert load("ex01_try_flow").parse_int_or_default(text, -1) == expected


def test_parse_int_does_not_swallow_other_errors(load):
    m = load("ex01_try_flow")

    class Bad:
        def __int__(self):
            raise RuntimeError("bug")

    with pytest.raises(RuntimeError, match="bug"):
        m.parse_int_or_default(Bad(), 0)


def test_exception_lineage(load):
    m = load("ex01_try_flow")
    assert m.exception_lineage(KeyError("k")) == [
        "KeyError", "LookupError", "Exception", "BaseException", "object"]
    assert m.exception_lineage(FileNotFoundError())[:2] == ["FileNotFoundError", "OSError"]
    lineage = m.exception_lineage(KeyboardInterrupt())
    assert "Exception" not in lineage and lineage[1] == "BaseException"


def test_finally_runs_on_return(load):
    m = load("ex01_try_flow")
    log = []
    assert m.return_then_finally(log) == "from try"
    assert log == ["try body", "finally ran"]
