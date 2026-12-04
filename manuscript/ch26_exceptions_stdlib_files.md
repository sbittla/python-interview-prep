# Chapter 26. Exceptions, Stdlib Tour and File Handling

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 4–5 hours · **Prerequisites:** Chapters 5, 7, 25

Home for exceptions, files and everyday stdlib modules. Taught elsewhere: context managers
(§25.8), float vs `Decimal` (§7.8), Unicode (§7.23), log analysis (§30.1), `TaskGroup` (§28.6).

**Learning objectives**

- Predict `try/except/else/finally` order; design, chain and group exceptions.
- Handle text, bytes, CSV, JSON, regexes and time zones without the classic traps.
- Use logging, pickle and imports safely.

> **Recognise it**
>
> | You hear / see | Reach for |
> |---|---|
> | "skip bad records but report them" | specific `except` + collect `(line, reason)` |
> | "report every invalid field, not just the first" | `ExceptionGroup` + `except*` (3.11+) |
> | "quoted commas", "money" | `csv.DictReader`, `Decimal` |
> | "add N hours", "users in many time zones" | aware datetimes, UTC inside, `zoneinfo` |

## 26.1 `try/except/else/finally`; exception hierarchy

`else` runs only if `try` raised nothing; `finally` runs on every path, including `return`. Keep
the `try` body to the line that can fail, so a bug in follow-up code is not mistaken for the
failure you expected.

```python
def run_steps(value, divisor):
    trace, result = [], None
    try:
        trace.append("try")
        result = value / divisor          # keep only the risky line here
    except ZeroDivisionError:
        trace.append("except ZeroDivisionError")
    except TypeError:
        trace.append("except TypeError")
    else:
        trace.append("else")              # only when try raised nothing
    finally:
        trace.append("finally")           # always: success, error, return
    return trace + [f"result={result}"]

for args in [(10, 2), (10, 0), (10, "2")]:
    print(run_steps(*args))
```

```text
['try', 'else', 'finally', 'result=5.0']
['try', 'except ZeroDivisionError', 'finally', 'result=None']
['try', 'except TypeError', 'finally', 'result=None']
```

| Branch | Members | Catch? |
|---|---|---|
| `BaseException` only | `KeyboardInterrupt`, `SystemExit`, `GeneratorExit` | almost never |
| `Exception` | `LookupError` (`KeyError`, `IndexError`), `ArithmeticError`, `OSError` (`FileNotFoundError`), `ValueError` (`UnicodeDecodeError`, `JSONDecodeError`) | the leaf you can handle |

Clauses are tried in order, so list subclasses first. *Wrong-but-tempting:* bare `except:` (also
catches Ctrl-C); `except Exception: pass` (a typo becomes a silent `None`); `return` inside
`finally`, which discards the in-flight exception (3.14: `SyntaxWarning`, also for
`break`/`continue` leaving `finally`; PEP 765). On CPython 3.11+ a `try` that does not raise
costs almost nothing; raising is the expensive part.

## 26.2 Raising, re-raising, custom exceptions, exception chaining

A bare `raise` inside `except` re-raises unchanged. Give a library one base class whose
subclasses carry data as attributes: callers write one `except AppError` and never parse
messages (ex02 maps `code`/`status` to HTTP once and lets bugs propagate).

**Worked problem (ex03): a config loader.** Parse JSON into `{"host", "port"}`; every failure
must raise `ConfigError`, keeping useful causes.

- *Rung 1:* `except Exception: raise ConfigError("bad config")`: vague, and a real bug
  (`NameError`) is disguised as bad config. The original survives only as the implicit
  `__context__` ("During handling of the above exception, another exception occurred").
- *Rung 2:* specific clauses, original text pasted into the message; the object is still lost.
- *Rung 3:* `raise ConfigError(...) from exc` stores it on `__cause__` ("The above exception was
  the direct cause of the following exception"); `from None` suppresses pure noise. All rungs
  are O(1) per failure; moving up buys diagnosability.

```python
import json
import operator

class ConfigError(Exception):
    pass

def load_config(text):
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConfigError("config is not valid JSON") from exc
    if not isinstance(raw, dict):
        raise ConfigError(f"config must be a JSON object, got {type(raw).__name__}")
    try:
        host, port = raw["host"], raw["port"]
    except KeyError as exc:
        raise ConfigError(f"missing key: {exc.args[0]}") from exc
    try:
        port = operator.index(port)          # TypeError for "80", 80.0, None
    except TypeError:
        raise ConfigError("port must be an int in 1..65535") from None
    if isinstance(raw["port"], bool) or not 1 <= port <= 65535:
        raise ConfigError("port must be an int in 1..65535")
    return {"host": host, "port": port}

for text in ['{"host": "db", "port": 5432}', '{"port": 8080}', '{"host": "db", "port": "80"}']:
    try:
        print(load_config(text))
    except ConfigError as err:
        print(f"{err} <- {err.__cause__!r}")
```

```text
{'host': 'db', 'port': 5432}
missing key: host <- KeyError('host')
port must be an int in 1..65535 <- None
```

→ repo: `chapters/ch26_exceptions_stdlib_files/solutions/ex03_exception_chaining.py` (adds
`describe_chain`, which walks `__cause__`/`__context__`).

*Edge cases:* `[1, 2]` is valid JSON but not an object; `true` passes `operator.index` (bool is
an int, §7.6); ports 0 and 65536. *Wrong-but-tempting:* `raw.get("port", 80)` invents a value;
branching on `str(exc)`.

## 26.3 Exception groups (`except*`) ◆

**Python 3.11+.** `ExceptionGroup(msg, errors)` raises unrelated failures together: batch
validation, or `asyncio.TaskGroup` (§28.6). Each `except*` clause receives a sub-group of the
matching leaves; several can run; unmatched leaves re-raise.

```python
# Python 3.11+: ExceptionGroup, except* and add_note do not exist on 3.10.
def validate(records):
    errors = []
    for i, rec in enumerate(records):
        try:
            if "id" not in rec:
                raise KeyError("id")
            if rec["amount"] < 0:
                raise ValueError(f"amount {rec['amount']} < 0")
        except (KeyError, ValueError) as err:
            err.add_note(f"record #{i}")
            errors.append(err)
    if errors:
        raise ExceptionGroup("invalid records", errors)

records = [{"id": 1, "amount": 5}, {"amount": 3}, {"id": 3, "amount": -1}, {"id": 4, "amount": -2}]
try:
    validate(records)
except* KeyError as eg:                       # eg holds only the KeyErrors
    print("missing key:", [e.__notes__ for e in eg.exceptions])
except* ValueError as eg:                     # this clause runs too
    print("bad amount:", [str(e) for e in eg.exceptions])
```

```text
missing key: [['record #1']]
bad amount: ['amount -1 < 0', 'amount -2 < 0']
```

Ladder: stop at the first error → collect strings (types lost) → a group: O(n) time.

## 26.4 File I/O: text vs binary, encodings, `pathlib`

Text mode decodes to `str` and translates `\r\n` to `\n`; `"rb"` gives raw `bytes`. Always pass
`encoding="utf-8"`: otherwise Python uses the locale encoding (often cp1252 on Windows). PEP 686
turns on UTF-8 Mode by default from 3.15 (opt out with `PYTHONUTF8=0`); pass `encoding=` anyway
for 3.10–3.14. Latin-1 decodes *any* bytes, so as a fallback it proves nothing.

**Worked problem (ex05): count lines in a huge file; replace it safely.**

- *Rung 1:* `len(open(p).read().split("\n"))`: O(n) memory, locale encoding, unclosed file, and
  one extra "line" after a trailing newline.
- *Rung 2:* `with open(p, encoding="utf-8")` + `read().splitlines()`: correct, still O(n) memory.
- *Rung 3:* iterate the file: O(n) time, O(longest line) memory. Why: works at 10 GB.

A crash mid-write leaves a truncated file, so write a temporary file in the *same* folder,
`fsync` it (else power loss can leave it empty), then `os.replace` it over the target. Readers
then see the old or the new file, never half: guaranteed on POSIX within one file system (also
fsync the directory for a durable rename); on Windows it is best effort, and `os.replace`
raises `PermissionError` while another handle has the target open.

```python
import os
import tempfile
from pathlib import Path

def count_lines(path):
    with open(path, encoding="utf-8") as fh:
        return sum(1 for _ in fh)                 # streams line by line

def atomic_write_text(path, text):
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")   # same folder
    try:
        with open(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())                 # data on disk first
        os.replace(tmp, path)                     # atomic rename (POSIX)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise

with tempfile.TemporaryDirectory() as tmp:
    todo = Path(tmp) / "notes" / "todo.txt"
    todo.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(todo, "buy milk\nship it\n")
    print(todo.name, todo.stem, todo.suffix, todo.parent.name)
    naive = len(todo.read_text(encoding="utf-8").split("\n"))
    print("split:", naive, "| streamed:", count_lines(todo))
    print(sorted(p.relative_to(tmp).as_posix() for p in Path(tmp).rglob("*")))
```

```text
todo.txt todo .txt notes
split: 3 | streamed: 2
['notes', 'notes/todo.txt']
```

*Edge cases:* empty file, no trailing newline, `FileNotFoundError` (an `OSError`),
`UnicodeDecodeError` (a `ValueError`).

## 26.5 CSV and JSON handling

**Worked problem (ex06): orders CSV → revenue JSON.** Rows contain quoted commas and a bad
quantity (`two`). Return typed orders, bad rows with line numbers, and a JSON report.

- *Rung 1:* `line.split(",")`: O(n) but wrong; `"Widget, large"` becomes two fields.
- *Rung 2:* `csv.reader` handles quoting, but `row[3]` breaks when columns move.
- *Rung 3:* `csv.DictReader` + one converter per field; collect bad rows instead of crashing.
  O(n) time; aggregate while reading for O(customers) memory.

```python
import csv
import io
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

CSV = """order_id,customer,item,quantity,unit_price,order_date
1001,Acme Corp,"Widget, large",3,19.99,2026-01-05
1002,Globex,Gadget,10,4.50,2026-01-06
1004,Initech,Stapler,two,7.25,2026-01-10
1005,Globex,"Widget, large",2,19.99,2026-01-12
"""
CONVERTERS = {"order_id": int, "quantity": int, "unit_price": Decimal,
              "order_date": date.fromisoformat}

def load_orders(fh):
    orders, bad = [], []
    reader = csv.DictReader(fh)
    for row in reader:
        try:
            orders.append({**row, **{f: conv(row[f]) for f, conv in CONVERTERS.items()}})
        except (ValueError, TypeError, InvalidOperation) as exc:   # TypeError: short row
            bad.append((reader.line_num, type(exc).__name__))
    return orders, bad

def to_json(report):
    def default(obj):                      # called only for types json cannot encode
        if isinstance(obj, (Decimal, date)):
            return str(obj)
        raise TypeError(f"not JSON serialisable: {type(obj).__name__}")
    return json.dumps(report, default=default, sort_keys=True)

orders, bad = load_orders(io.StringIO(CSV, newline=""))
revenue = defaultdict(Decimal)
for o in orders:
    revenue[o["customer"]] += o["quantity"] * o["unit_price"]
print(len(orders), bad)
print(to_json({"revenue": revenue, "day": date(2026, 1, 31)}))
```

```text
3 [(4, 'ValueError')]
{"day": "2026-01-31", "revenue": {"Acme Corp": "59.97", "Globex": "84.98"}}
```

→ repo: `chapters/ch26_exceptions_stdlib_files/solutions/ex06_csv_json.py` (reads
`data/orders.csv`, names the bad field, writes with `DictWriter`).

*Edge cases:* header-only file; short rows (missing fields are `None`); `Decimal("abc")` raises
`InvalidOperation`, an `ArithmeticError`. *Wrong-but-tempting:* money as `float` (§7.8); no
`newline=""` (blank lines from `DictWriter` on Windows). JSON loses types (tuples → lists,
`int` keys → strings), and `json.dumps(float("nan"))` emits non-standard `NaN` unless
`allow_nan=False`.

## 26.6 `re` regular expressions for interviews

| Call | Does |
|---|---|
| `match` / `fullmatch` / `search` | anchor at start / at both ends / scan anywhere |
| `findall` / `finditer` | all matches (strings; group text for one group, tuples for several) / `Match` objects, lazily |
| `sub(pat, fn, s)` | replace; `fn(match)` computes each replacement |

```python
import re

LINE_RE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+)\s+\[(?P<component>\w+)\] (?P<message>.*)")
DURATION_RE = re.compile(r"\b(\d+)ms\b")
REQ_RE = re.compile(r"REQ-(\d+)")

line = "2026-01-05 09:16:44 ERROR [db] timeout after 3000ms, retry 12ms request_id=REQ-48213"
m = LINE_RE.fullmatch(line)
print(m["level"], m["component"])
print([int(d.group(1)) for d in DURATION_RE.finditer(line)])
print(REQ_RE.sub(lambda d: "REQ-" + "*" * (len(d[1]) - 2) + d[1][-2:], m["message"]))
print(LINE_RE.fullmatch("this line is garbage and should be skipped"))
print(re.findall(r"<b>.*</b>", "<b>x</b><b>y</b>"), re.findall(r"<b>.*?</b>", "<b>x</b><b>y</b>"))
```

```text
ERROR db
[3000, 12]
timeout after 3000ms, retry 12ms request_id=REQ-***13
None
['<b>x</b><b>y</b>'] ['<b>x</b>', '<b>y</b>']
```

Use raw strings; `.*` is greedy, `.*?` lazy. The tempting `line.split(maxsplit=4)` accepts the
garbage line as a record dated `'this'`; `fullmatch` rejects it. Nested quantifiers such as
`(a+)+$` can backtrack exponentially; never regex HTML.

## 26.7 `datetime`, `time`, `zoneinfo`

Compute in UTC with *aware* datetimes; convert to a `ZoneInfo` (3.9+; Windows needs `tzdata`)
for display. Ordering or subtracting naive vs aware raises `TypeError`; `==` is silently
`False`. `datetime.utcnow()` is naive and deprecated since 3.12: use
`datetime.now(timezone.utc)`. Time durations with `time.perf_counter()`, not `time.time()`.

**Worked problem (ex08): add n business days.** *Rung 1:* step a day at a time: O(n).
*Rung 2:* five business days are seven calendar days, so `divmod(n, 5)` jumps whole weeks; at
most four business days (≤ 6 calendar steps) remain: O(1). Move a weekend start back to Friday
first. Why move up: `n = 10**6` is one `divmod`, not 1.4 million steps. ex08 tests rung 2
against rung 1.

```python
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo          # 3.9+; Windows needs `pip install tzdata`

def add_business_days(start, n):
    if n < 0:
        raise ValueError("n must be >= 0")
    if n == 0:
        return start
    current = start - timedelta(days=max(0, start.weekday() - 4))   # Sat/Sun -> Fri
    weeks, rest = divmod(n, 5)
    current += timedelta(weeks=weeks)          # 5 business days = 7 calendar days
    while rest:                                # <= 4 business days, <= 6 steps
        current += timedelta(days=1)
        if current.weekday() < 5:
            rest -= 1
    return current

print(add_business_days(date(2026, 1, 9), 1), add_business_days(date(2026, 1, 7), 12))

ny = ZoneInfo("America/New_York")
start = datetime(2026, 3, 8, 1, 30, tzinfo=ny)          # spring-forward day
print((start + timedelta(hours=1)).isoformat())          # wall-clock arithmetic
utc = start.astimezone(timezone.utc) + timedelta(hours=1)
print(utc.astimezone(ny).isoformat())                    # elapsed-time arithmetic
```

```text
2026-01-12 2026-01-23
2026-03-08T02:30:00-05:00
2026-03-08T03:30:00-04:00
```

*Wrong-but-tempting:* `aware + timedelta` in one zone is wall-clock
arithmetic: 02:30 was skipped. *Edge cases:* weekend starts, `n = 0`, year ends, the repeated hour
when clocks fall back (`fold`).

## 26.8 `logging` basics

Code calls `logging.getLogger(__name__)`; the application configures handlers once. A record
must pass the logger's level *and* the handler's; children propagate to ancestors' handlers.
Lazy `%s` arguments are never formatted at disabled levels; an f-string always is.

```python
import io
import logging

log = logging.getLogger("orders")             # in a module: getLogger(__name__)
buf = io.StringIO()
handler = logging.StreamHandler(buf)          # the application configures handlers, once
handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
log.addHandler(handler)
log.setLevel(logging.INFO)
log.propagate = False

log.debug("processing %s", 2)                 # below INFO: never formatted
log.warning("skipping negative item %s", -1)
logging.getLogger("orders.db").error("pool exhausted")   # child -> "orders" handler
print(buf.getvalue(), end="")
```

```text
WARNING:orders:skipping negative item -1
ERROR:orders.db:pool exhausted
```

Pitfalls: `basicConfig()` in libraries (repeat calls are no-ops unless `force=True`); adding
handlers on every call (duplicate lines).

## 26.9 `pickle` (security warning) and `shelve` ○

**Loading a pickle runs code**: `__reduce__` names any callable for `loads` to call. Never
unpickle untrusted data; use JSON across trust boundaries. ex10 proves it harmlessly and
blocks it with a `find_class` allow-list (defence in depth, not a sandbox). `shelve` is a persistent
dict of pickled values: same warning.

## 26.10 Modules, packages, `__name__ == "__main__"`, imports

A module body runs once per process; later imports return the cached object in `sys.modules`.
Importing `shop.cart` runs `shop/__init__.py` first. `__name__` is the dotted name when imported
and `"__main__"` under `python file.py` or `python -m pkg.mod`, hence the guard (a script that
is also imported runs twice: as `__main__` and as `mod`). ex11 shows this with `runpy`:

```text
import shop.cart 3 times -> bodies run: ['shop', 'shop.cart']
python shop/cart.py  : ImportError: attempted relative import with no known parent package
import loop_a: ImportError: cannot import name 'VALUE' from partially initialized module 'loop_a' (most likely due to a circular import)
```

Relative imports need a package: use `-m`. The circular pair fails when imported via `loop_a`
(via `loop_b` it works); fix it by moving shared code to a third module. A local `random.py`
shadows the stdlib one, because the script's folder is first on `sys.path`.

## Interviewer's view

- **Rewarded:** narrow `try`; domain exceptions; `from exc`; explicit encodings; streaming;
  UTC inside.
- **Penalised:** bare `except`; `except Exception: pass`; `split(",")` for CSV; naive datetimes;
  `pickle.loads` on input.

## Exercises

All in `chapters/ch26_exceptions_stdlib_files/`.

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | try/except/else/finally trace | ★ | control flow |
| ex02 | Exception hierarchy + boundary | ★ | domain errors |
| ex03 | Config loader | ★ | chaining |
| ex04 | Batch validation (3.11+) | ◆ | `except*` |
| ex05 | pathlib, encodings, atomic write | ★ | streaming |
| ex06 | CSV in, JSON out | ★ | `DictReader`, `Decimal` |
| ex07 | Log regexes | ★ | named groups |
| ex08 | Business days and DST | ★ | O(1) dates |
| ex09 | Testable logging | ★ | handlers |
| ex10 | pickle hole, shelve | ○ | allow-list |
| ex11 | Modules and imports | ★ | `__name__` |

## Checkpoint quiz

1. When does `else` run, and why not put that code inside `try`?
2. `raise X from exc` vs `raise X from None` vs plain `raise X` inside `except`?
3. Why does `len(text.split("\n"))` overcount lines?
4. Why open CSV files with `newline=""`?
5. Why is NY 01:30 + `timedelta(hours=1)` 02:30 on spring-forward day?

<details>
<summary>Answers</summary>

1. Only if `try` raised nothing; inside `try`, its errors would hit the wrong handlers.
2. `__cause__` set ("direct cause"); context suppressed; only the implicit `__context__`.
3. A trailing newline leaves an empty last element.
4. The `csv` module handles line endings itself; translation breaks quoted newlines and adds
   blank lines on Windows.
5. Aware arithmetic in one zone is wall-clock arithmetic; go through UTC.

</details>

## Summary card

- `else` = success only; `finally` = always; never catch `BaseException`.
- Domain base exception; `from exc`; `from None` for noise; `except*` (3.11+).
- `encoding="utf-8"`; iterate files; temp file + `os.replace`.
- `DictReader` + `newline=""` + converters; JSON `default=`; `Decimal` money.
- Regex: raw, compiled, named groups, `fullmatch`. Dates: aware, UTC inside.
- `getLogger(__name__)`, lazy `%s`. No untrusted pickles. Modules run once; use `-m`.
