"""
Exercise 04 — Mocking External Calls with unittest.mock     [Tier: ★ Core]
Chapter 31 · Pattern: Mock / patch / side_effect / autospec · Target time: 30 min

Problem
-------
A heat-alert job asks a weather service for each city's temperature and notifies an on-call
address when a city is at or above a threshold. Two pieces of code talk to the outside world:

* ``fetch_temperature(city, base_url)`` calls ``urlopen`` and parses JSON ``{"temp_c": 31.5}``.
* ``check_heat_alerts(cities, get_temp, notifier, threshold)`` takes its collaborators as
  arguments (dependency injection). A city whose lookup raises ``ConnectionError`` is reported
  as ``"<city>: unavailable"`` and must not stop the job.

Implement both and test them without the network: inject ``Mock`` objects into
``check_heat_alerts`` and ``patch`` ``urlopen`` where ``fetch_temperature`` looks it up.

Examples
--------
>>> notifier = Mock()
>>> check_heat_alerts(["Pune", "Oslo"], {"Pune": 38.0, "Oslo": 9.0}.get, notifier, 35.0)
['Pune']
>>> notifier.send.call_args
call('oncall@example.com', 'Heat alert: Pune at 38.0C')

Constraints
-----------
- No real network access in tests. Tests must run in milliseconds.

Hints
-----
- ``Mock(side_effect=[ConnectionError("x"), 40.0])`` raises then returns, one per call.
- ``Mock(spec=EmailNotifier)`` rejects attributes the real class lacks.
- Patch ``urlopen`` in THIS module (``mock.patch.object(module, "urlopen")``), and make the
  fake support ``with``: ``response.__enter__.return_value = response``.

Follow-ups
----------
- "Patch where it is looked up, not where it is defined": ``fetch_temperature`` uses the name
  ``urlopen`` imported into *this* module, so that is the name to replace.
- Why ``spec``/``autospec``? A bare Mock accepts any attribute, so a typo like
  ``notifier.sned(...)`` silently "works" in tests.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable
from typing import Protocol
from unittest import mock
from unittest.mock import MagicMock, Mock, call
from urllib.parse import quote
from urllib.request import urlopen

import pytest


class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...


class EmailNotifier:
    """The production notifier (would talk to SMTP). Tests never use it directly."""

    def send(self, to: str, message: str) -> None:  # pragma: no cover - real side effect
        raise RuntimeError("no SMTP server in this environment")


def fetch_temperature(city: str, base_url: str = "https://weather.example.com") -> float:
    raise NotImplementedError("TODO")


def check_heat_alerts(
    cities: list[str],
    get_temp: Callable[[str], float],
    notifier: Notifier,
    threshold: float = 35.0,
    recipient: str = "oncall@example.com",
) -> list[str]:
    raise NotImplementedError("TODO")


def solve(cities: list[str], temps: dict[str, float], threshold: float = 35.0) -> list[str]:
    return check_heat_alerts(cities, temps.__getitem__, Mock(spec=EmailNotifier), threshold)


# ------------------------------------------------------------------ embedded pytest suite
# TODO: write your pytest tests in this section (see the Problem); run them with
# python -m pytest exercises/<this file>  or  python exercises/<this file>


def _fake_response(body: bytes) -> MagicMock:
    response = MagicMock()
    response.read.return_value = body
    response.__enter__.return_value = response  # support "with urlopen(...) as response"
    return response


def main() -> None:
    notifier = Mock(spec=EmailNotifier)
    temps = {"Pune": 38.0, "Oslo": 9.0}
    print("alerts:", check_heat_alerts(["Pune", "Oslo"], temps.get, notifier, 35.0))
    print("notifier.send calls:", notifier.send.call_args_list)

    flaky = Mock(side_effect=[ConnectionError("timeout"), 41.2])
    print("with an outage:", check_heat_alerts(["Lima", "Cairo"], flaky, notifier))
    print("get_temp was called with:", flaky.call_args_list)

    loose = Mock()
    loose.sned("typo goes unnoticed")
    print("bare Mock accepted a typo; recorded calls:", loose.mock_calls)

    this_module = sys.modules[__name__]
    with mock.patch.object(this_module, "urlopen",
                           return_value=_fake_response(b'{"temp_c": 27.25}')) as fake:
        print("fetch_temperature with patched urlopen:", fetch_temperature("Rio"))
        print("urlopen called with:", fake.call_args)
    print()
    from ch31_testkit import print_results, run_embedded_tests

    print_results(run_embedded_tests(__file__))


if __name__ == "__main__":
    main()
