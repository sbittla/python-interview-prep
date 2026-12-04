"""
Exercise 01 — Duration Parser with a pytest Suite         [Tier: ★ Core]
Chapter 31 · Pattern: pytest fixtures + parametrize · Target time: 25 min

Problem
-------
Write ``parse_duration(text)`` that turns a human duration such as ``"1h30m"`` or
``"2d 4h 5s"`` into a whole number of seconds, then write a pytest suite for it that uses
parametrisation (with readable ids), ``pytest.raises``, a plain fixture, a yield fixture with
teardown, and a parametrised fixture.

Rules: units are d (86400 s), h (3600 s), m (60 s), s (1 s). Each unit appears at most once
and in that descending order. Spaces between tokens are allowed. Anything else is a
``ValueError``; a non-string argument is a ``TypeError``.

Examples
--------
>>> parse_duration("1h30m")
5400
>>> parse_duration("2d 4h 5s")
187205
>>> parse_duration("90")
Traceback (most recent call last):
ValueError: bad token at position 0: '90'

Constraints
-----------
- Input length <= 100 characters; numbers are non-negative integers.

Hints
-----
- Scan with ``pattern.match(text, pos)`` in a loop so no character is skipped.
- Keep the rank of the last unit seen ("dhms".index(unit)) to reject repeats and bad order.
- ``pytest.param(..., id="...")`` gives readable test ids; ``pytest.raises(E, match=...)``
  checks the message; a fixture with ``yield`` runs its teardown after the test;
  ``@pytest.fixture(params=[...])`` runs each dependent test once per param.

Follow-ups
----------
- Allow fractional values ("1.5h")? Then return a float or Decimal and say so in the API.
- Should "0s" be valid? (Yes here; a timeout API might reject it.)
- How would you add property-style tests? (See Exercise 03: format then parse round trip.)
"""
from __future__ import annotations

import re

import pytest

UNIT_SECONDS = {"d": 86_400, "h": 3_600, "m": 60, "s": 1}
UNIT_ORDER = "dhms"
_TOKEN = re.compile(r"\s*(\d+)\s*([dhms])\s*")


def parse_duration(text: str) -> int:
    raise NotImplementedError("TODO")


def solve(text: str) -> int:
    return parse_duration(text)


# --------------------------------------------------------------------------- embedded tests
# TODO: write your pytest tests in this section (see the Problem); run them with
# python -m pytest exercises/<this file>  or  python exercises/<this file>


def main() -> None:
    for text in ["45s", "1h30m", "2d 4h 5s", "1d1h1m1s"]:
        print(f"parse_duration({text!r}) = {parse_duration(text)}")
    for bad in ["90", "1m1h", ""]:
        try:
            parse_duration(bad)
        except ValueError as exc:
            print(f"parse_duration({bad!r}) -> ValueError: {exc}")
    print()
    from ch31_testkit import print_results, run_embedded_tests

    print_results(run_embedded_tests(__file__))


if __name__ == "__main__":
    main()
