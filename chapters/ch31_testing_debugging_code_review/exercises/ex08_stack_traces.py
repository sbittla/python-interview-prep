"""
Exercise 08 — Reading Stack Traces Fast                     [Tier: ★ Core]
Chapter 31 · Pattern: parse the traceback bottom-up · Target time: 25 min

Problem
-------
Write ``summarize_traceback(text, project="app/")`` that reads a CPython traceback (as printed
to stderr) and returns a ``Summary``:

- ``error``    — the final ``Type: message`` line (the exception that escaped);
- ``frames``   — every ``(file, line, function)`` of the LAST traceback block, outermost first;
- ``blame``    — the deepest frame whose file contains ``project`` (your code, not the library);
- ``chain``    — every exception line in print order, each tagged ``"cause"`` (explicit
  ``raise ... from``), ``"context"`` (raised while handling another) or ``"final"``;
- ``origin``   — the deepest project frame of the FIRST block: where the chain started.

Then use it on real tracebacks produced by ``traceback.format_exception``.

Examples
--------
>>> s = summarize_traceback(SAMPLE)
>>> s.error
"KeyError: 'price'"
>>> s.blame
('app/pricing.py', 5, 'unit_price')

Constraints
-----------
- Ignore source lines and the ``~~~^^^`` marker lines under them. Fine-grained ``^`` markers
  arrived in 3.11; the ``~``/``^`` split on calls and marks under whole-line calls are 3.13+.
  ``SAMPLE`` is a real Python 3.13 traceback.
- A traceback can contain several blocks joined by the two chaining sentences.

Hints
-----
- Frame lines look like ``  File "x.py", line 12, in func``; source and ``~~~^^^`` lines
  are indented and are not frames.
- The exception line is the unindented ``Type: message`` after the frames.
- The two chaining sentences separate blocks: the first block printed is the original error.

Follow-ups
----------
- ``raise NewError(...) from None`` hides the context; when is that right? (Clean API errors.)
- Python 3.11 added ``add_note``; notes print after the message line.
- ``ExceptionGroup`` tracebacks (3.11+, ``except*``) nest with ``|`` prefixes; not handled here.
"""
from __future__ import annotations

import json
import re
import traceback
from dataclasses import dataclass, field

CAUSE = "The above exception was the direct cause of the following exception:"
CONTEXT = "During handling of the above exception, another exception occurred:"
_FRAME = re.compile(r'^\s*File "(?P<file>[^"]+)", line (?P<line>\d+), in (?P<func>\S+)')
_ERROR = re.compile(r"^(?P<type>[A-Za-z_][\w.]*)(?::\s?(?P<msg>.*))?$")

SAMPLE = """\
Traceback (most recent call last):
  File "app/main.py", line 4, in <module>
    report(orders)
    ~~~~~~^^^^^^^^
  File "app/report.py", line 7, in report
    total += unit_price(order) * order["qty"]
             ~~~~~~~~~~^^^^^^^
  File "app/pricing.py", line 5, in unit_price
    return catalogue[order["sku"]]["price"]
           ~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^
KeyError: 'price'
"""


@dataclass
class Summary:
    error: str
    frames: list[tuple[str, int, str]] = field(default_factory=list)
    blame: tuple[str, int, str] | None = None
    chain: list[tuple[str, str]] = field(default_factory=list)
    origin: tuple[str, int, str] | None = None


def summarize_traceback(text: str, project: str = "app/") -> Summary:
    raise NotImplementedError("TODO")


def solve(text: str, project: str = "app/") -> Summary:
    return summarize_traceback(text, project)


# ------------------------------------------------------------------ real tracebacks to read
def load_config(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"bad config: {exc.msg}") from exc


def port_of(raw: str) -> int:
    try:
        return load_config(raw)["port"]
    except KeyError:
        return int("default")                        # bug inside the handler


def capture(func, *args) -> str:
    """Run func, return its formatted traceback with paths reduced to stable names."""
    try:
        func(*args)
    except Exception as exc:  # noqa: BLE001 - demo
        text = "".join(traceback.format_exception(exc))
    else:
        return ""
    text = re.sub(r'File "[^"]*[\\/](ex08_stack_traces\.py)"', r'File "app/\1"', text)
    return re.sub(r'File "[^"]*[\\/]json[\\/]([\w.]+)"', r'File "lib/json/\1"', text)


def main() -> None:
    s = summarize_traceback(SAMPLE)
    print("SAMPLE:", s.error, "| blame:", s.blame, "| depth:", len(s.frames))

    for title, func, arg in [("explicit cause (raise ... from)", port_of, "{bad json"),
                             ("error inside an except block", port_of, '{"host": "x"}')]:
        s = summarize_traceback(capture(func, arg))
        print(f"\n{title}:")
        for err, how in s.chain:
            print(f"  [{how:<7}] {err}")
        print("  frames:", [f"{f[0].split('/')[-1]}:{f[2]}" for f in s.frames])
        print("  blame: ", s.blame[2], "line", s.blame[1], "| origin:", s.origin[2], "line",
              s.origin[1])


if __name__ == "__main__":
    main()
