import json

import pytest


def test_valid_config(load):
    m = load("ex03_exception_chaining")
    assert m.load_config('{"host": "db", "port": 5432}') == {"host": "db", "port": 5432}
    assert m.load_config('{"host": "h", "port": 1, "extra": true}') == {"host": "h", "port": 1}
    assert m.load_config('{"host": "h", "port": 65535}')["port"] == 65535


def test_invalid_json_is_chained(load):
    m = load("ex03_exception_chaining")
    with pytest.raises(m.ConfigError, match="not valid JSON") as info:
        m.load_config('{"host": "db"')
    assert isinstance(info.value.__cause__, json.JSONDecodeError)


def test_missing_key_is_chained(load):
    m = load("ex03_exception_chaining")
    with pytest.raises(m.ConfigError, match="missing key: host") as info:
        m.load_config('{"port": 1}')
    assert isinstance(info.value.__cause__, KeyError)
    assert m.describe_chain(info.value) == ["ConfigError: missing key: host",
                                            "  caused by KeyError: 'host'"]


@pytest.mark.parametrize("port", ['"80"', "80.0", "true", "0", "65536", "-1", "null"])
def test_bad_port(load, port):
    m = load("ex03_exception_chaining")
    with pytest.raises(m.ConfigError, match="port must be an int") as info:
        m.load_config('{"host": "db", "port": %s}' % port)
    assert info.value.__cause__ is None
    assert m.describe_chain(info.value) == ["ConfigError: port must be an int in 1..65535"]


@pytest.mark.parametrize("text", ["[1, 2]", "null", "3", '"s"'])
def test_non_object_json(load, text):
    m = load("ex03_exception_chaining")
    with pytest.raises(m.ConfigError, match="JSON object"):
        m.load_config(text)


@pytest.mark.parametrize("host", ['""', "5", "null"])
def test_bad_host(load, host):
    m = load("ex03_exception_chaining")
    with pytest.raises(m.ConfigError, match="host"):
        m.load_config('{"host": %s, "port": 80}' % host)


def test_implicit_context(load):
    m = load("ex03_exception_chaining")
    err = m.implicit_context()
    assert isinstance(err, RuntimeError)
    assert err.__cause__ is None and isinstance(err.__context__, KeyError)
    assert not err.__suppress_context__
    assert m.describe_chain(err) == ["RuntimeError: handler failed",
                                     "  during handling of KeyError: 'missing'"]


def test_describe_chain_multi_level_and_suppressed(load):
    m = load("ex03_exception_chaining")
    assert m.describe_chain(ValueError("solo")) == ["ValueError: solo"]
    try:
        try:
            try:
                raise OSError("disk")
            except OSError as e:
                raise KeyError("k") from e
        except KeyError:
            raise RuntimeError("top")
    except RuntimeError as top:
        assert m.describe_chain(top) == ["RuntimeError: top",
                                         "  during handling of KeyError: 'k'",
                                         "  caused by OSError: disk"]
    try:
        try:
            raise OSError("noise")
        except OSError:
            raise ValueError("clean") from None
    except ValueError as clean:
        assert m.describe_chain(clean) == ["ValueError: clean"]
