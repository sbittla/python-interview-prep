import pytest


def test_running_average(load):
    m = load("ex10_generator_send")
    avg = m.primed(m.running_average)()
    assert [avg.send(x) for x in (10, 20, 30)] == [10.0, 15.0, 20.0]
    with pytest.raises(StopIteration) as info:
        avg.send(None)
    assert info.value.value == {"count": 3, "average": 20.0}


def test_rounding_and_empty(load):
    m = load("ex10_generator_send")
    avg = m.primed(m.running_average)()
    assert avg.send(1) == 1.0 and avg.send(2) == 1.5 and avg.send(2) == 1.67
    empty = m.primed(m.running_average)()
    with pytest.raises(StopIteration) as info:
        empty.send(None)
    assert info.value.value == {"count": 0, "average": None}


def test_unprimed_send_fails(load):
    m = load("ex10_generator_send")
    with pytest.raises(TypeError):
        m.running_average().send(5)


def test_primed_preserves_metadata(load):
    m = load("ex10_generator_send")
    wrapped = m.primed(m.running_average)
    assert wrapped.__name__ == "running_average"
    assert wrapped().gi_frame is not None      # paused at the first yield, not finished


def test_collect_summaries(load):
    m = load("ex10_generator_send")
    out = m.collect_summaries({"latency": [12, 35, 9], "size": [100, 300], "none": []})
    assert out == {"latency": {"count": 3, "average": 18.67},
                   "size": {"count": 2, "average": 200.0},
                   "none": {"count": 0, "average": None}}
    assert m.collect_summaries({}) == {}


def test_close(load):
    m = load("ex10_generator_send")
    g = m.primed(m.running_average)()
    g.send(1)
    g.close()
    with pytest.raises(StopIteration):
        g.send(2)
