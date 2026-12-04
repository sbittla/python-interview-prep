import sys
from unittest import mock
from unittest.mock import MagicMock, Mock, call

import pytest

M = "ex04_mocking_unittest_mock"


def test_alerts_and_notifications(load):
    m = load(M)
    notifier = Mock(spec=m.EmailNotifier)
    temps = {"Pune": 38.0, "Oslo": 9.0, "Dubai": 35.0}
    assert m.check_heat_alerts(list(temps), temps.__getitem__, notifier, 35.0) == ["Pune", "Dubai"]
    assert notifier.send.call_args_list == [
        call("oncall@example.com", "Heat alert: Pune at 38.0C"),
        call("oncall@example.com", "Heat alert: Dubai at 35.0C"),
    ]


def test_outage_does_not_stop_job(load):
    m = load(M)
    notifier = Mock(spec=m.EmailNotifier)
    get_temp = Mock(side_effect=[ConnectionError("down"), ConnectionError("down"), 50.0])
    assert m.check_heat_alerts(["A", "B", "C"], get_temp, notifier) == [
        "A: unavailable", "B: unavailable", "C"]
    notifier.send.assert_called_once()


def test_other_errors_propagate(load):
    m = load(M)
    with pytest.raises(KeyError):
        m.check_heat_alerts(["Nowhere"], {}.__getitem__, Mock(spec=m.EmailNotifier))


def test_empty_city_list(load):
    m = load(M)
    notifier = Mock(spec=m.EmailNotifier)
    assert m.check_heat_alerts([], Mock(), notifier) == []
    notifier.send.assert_not_called()


def test_custom_recipient_and_threshold(load):
    m = load(M)
    notifier = Mock(spec=m.EmailNotifier)
    m.check_heat_alerts(["X"], lambda c: 20.0, notifier, threshold=20.0, recipient="me@x")
    notifier.send.assert_called_once_with("me@x", "Heat alert: X at 20.0C")


def test_fetch_temperature_with_patched_urlopen(load):
    m = load(M)
    response = MagicMock()
    response.read.return_value = b'{"temp_c": -3}'
    response.__enter__.return_value = response
    with mock.patch.object(m, "urlopen", return_value=response) as fake:
        assert m.fetch_temperature("São Paulo", "https://w.test") == -3.0
    fake.assert_called_once_with("https://w.test/current?city=S%C3%A3o%20Paulo", timeout=5)


def test_fetch_temperature_bad_payload(load):
    m = load(M)
    response = MagicMock()
    response.read.return_value = b'{"temperature": 1}'
    response.__enter__.return_value = response
    with mock.patch.object(m, "urlopen", return_value=response):
        with pytest.raises(KeyError):
            m.fetch_temperature("Oslo")


def test_spec_rejects_typos(load):
    m = load(M)
    with pytest.raises(AttributeError):
        Mock(spec=m.EmailNotifier).sned("x", "y")
