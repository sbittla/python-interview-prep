import pytest

M = "ex08_stack_traces"

CHAINED = """\
Traceback (most recent call last):
  File "/srv/app/db.py", line 5, in connect
    sock.connect(addr)
  File "/usr/lib/python3.12/socket.py", line 99, in connect
    raise OSError("refused")
OSError: refused

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/srv/app/main.py", line 3, in <module>
    start()
  File "/srv/app/service.py", line 7, in start
    connect()
  File "/srv/lib/retry.py", line 40, in wrapper
    raise RuntimeError("gave up")
RuntimeError: gave up after 3 attempts
"""


def test_sample(load):
    m = load(M)
    s = m.summarize_traceback(m.SAMPLE)
    assert s.error == "KeyError: 'price'"
    assert [f[2] for f in s.frames] == ["<module>", "report", "unit_price"]
    assert s.blame == ("app/pricing.py", 5, "unit_price")
    assert s.chain == [("KeyError: 'price'", "final")]


def test_chained_with_library_frames(load):
    s = load(M).summarize_traceback(CHAINED)
    assert s.error == "RuntimeError: gave up after 3 attempts"
    assert s.chain == [("OSError: refused", "cause"), (s.error, "final")]
    assert s.blame == ("/srv/app/service.py", 7, "start")      # not the library frame
    assert s.origin == ("/srv/app/db.py", 5, "connect")
    assert len(s.frames) == 3


def test_no_project_frame_and_windows_paths(load):
    text = ('Traceback (most recent call last):\n'
            r'  File "C:\py\lib\json\decoder.py", line 1, in decode' '\n'
            'ValueError\n')
    s = load(M).summarize_traceback(text)
    assert s.error == "ValueError" and s.blame is None
    assert s.frames == [("C:/py/lib/json/decoder.py", 1, "decode")]


def test_no_exception_line(load):
    with pytest.raises(ValueError):
        load(M).summarize_traceback("all good\n")


def test_real_tracebacks(load):
    m = load(M)
    cause = m.summarize_traceback(m.capture(m.port_of, "{bad"))
    assert [how for _, how in cause.chain] == ["cause", "final"]
    assert cause.origin[2] == "load_config" and cause.error.startswith("ValueError: bad config")
    ctx = m.summarize_traceback(m.capture(m.port_of, '{"a": 1}'))
    assert ctx.chain[0] == ("KeyError: 'port'", "context")
    assert ctx.blame[2] == "port_of"
    assert m.capture(m.port_of, '{"port": 80}') == ""
