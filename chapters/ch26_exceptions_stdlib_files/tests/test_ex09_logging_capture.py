import io
import logging


def test_format_and_level(load):
    m = load("ex09_logging_capture")
    buf = io.StringIO()
    log = m.make_logger("t09.basic", buf, logging.INFO)
    log.debug("hidden")
    log.info("hello %s", "world")
    assert buf.getvalue() == "INFO:t09.basic:hello world\n"
    assert log.propagate is False


def test_idempotent_handlers(load):
    m = load("ex09_logging_capture")
    first, second = io.StringIO(), io.StringIO()
    m.make_logger("t09.twice", first)
    log = m.make_logger("t09.twice", second)
    assert len(log.handlers) == 1
    log.warning("once")
    assert first.getvalue() == "" and second.getvalue() == "WARNING:t09.twice:once\n"


def test_short_exception_formatter(load):
    m = load("ex09_logging_capture")
    buf = io.StringIO()
    log = m.make_logger("t09.exc", buf)
    try:
        {}["k"]
    except KeyError:
        log.exception("lookup failed")
    assert buf.getvalue() == "ERROR:t09.exc:lookup failed\n  ! KeyError: 'k'\n"
    assert "Traceback" not in buf.getvalue()


def test_process_info_level(load):
    m = load("ex09_logging_capture")
    buf = io.StringIO()
    log = m.make_logger("t09.proc", buf, logging.INFO)
    assert m.process([2, -1, 0, 4], log) == 0.75
    assert buf.getvalue().splitlines() == [
        "WARNING:t09.proc:skipping negative item -1",
        "ERROR:t09.proc:cannot invert item 0",
        "  ! ZeroDivisionError: division by zero",
    ]


def test_process_debug_and_empty(load):
    m = load("ex09_logging_capture")
    buf = io.StringIO()
    log = m.make_logger("t09.dbg", buf, logging.DEBUG)
    assert m.process([], log) == 0 and buf.getvalue() == ""
    assert m.process([3], log) == 0.3333
    assert buf.getvalue() == "DEBUG:t09.dbg:processing 3\n"


def test_child_propagates_to_parent_handler(load):
    m = load("ex09_logging_capture")
    buf = io.StringIO()
    m.make_logger("t09app", buf, logging.WARNING)
    child = logging.getLogger("t09app.db")
    child.info("filtered by inherited level")
    child.error("boom")
    assert buf.getvalue() == "ERROR:t09app.db:boom\n"
    assert child.getEffectiveLevel() == logging.WARNING


def test_lazy_arguments_not_formatted(load):
    m = load("ex09_logging_capture")
    calls = []

    class Spy:
        def __str__(self):
            calls.append(1)
            return "spy"

    log = m.make_logger("t09.lazy", io.StringIO(), logging.INFO)
    log.debug("value %s", Spy())
    assert calls == []
    log.info("value %s", Spy())
    assert calls == [1]
