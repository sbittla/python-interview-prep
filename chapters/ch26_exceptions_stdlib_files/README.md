# Chapter 26 — Exceptions, Stdlib Tour and File Handling

Manuscript: `manuscript/ch26_exceptions_stdlib_files.md`. Standard library only (plus the `tzdata`
package on Windows for named time zones; ex08 skips that demo/test without it).

| ID | Title | Tier | Pattern | Sections |
|---|---|---|---|---|
| ex01 | Trace try/except/else/finally | ★ Core | exception control flow, MRO of built-ins | 26.1 |
| ex02 | Custom exception hierarchy + HTTP-style boundary | ★ Core | domain errors, one `except AppError` | 26.1, 26.2 |
| ex03 | Config loader with `raise ... from ...` | ★ Core | explicit/implicit chaining, `from None` | 26.2 |
| ex04 | Batch validation with `ExceptionGroup` / `except*` (3.11+) | ◆ Extended | collect-all errors, `add_note`, `split` | 26.3 |
| ex05 | pathlib, encodings, streaming line count, atomic write | ★ Core | text vs bytes, O(1)-memory iteration, `os.replace` | 26.4 |
| ex06 | CSV in, JSON out (orders report) | ★ Core | `DictReader` + converters, `Decimal`, `json default=` | 26.5 |
| ex07 | Regex extraction from a log file | ★ Core | compiled named groups, `finditer`, `sub` with a function | 26.6 |
| ex08 | Business days, durations, UTC and DST | ★ Core | O(n) → O(1) date arithmetic, aware datetimes, `zoneinfo` | 26.7 |
| ex09 | Logging you can test | ★ Core | named loggers, handlers, custom `Formatter`, lazy args | 26.8 |
| ex10 | pickle's code-execution hole, restricted unpickler, shelve | ○ Reference | `__reduce__`, `find_class` allow-list | 26.9 |
| ex11 | Modules, packages, `__name__`, circular imports | ★ Core | import cache, `runpy`, relative imports | 26.10 |

Data: `data/orders.csv` (ex06), `data/app.log` (ex07). Every file-writing demo works inside a
`tempfile.TemporaryDirectory()` (tests use pytest's `tmp_path`) and never prints absolute paths.

## How to run

```bash
.venv/Scripts/python chapters/ch26_exceptions_stdlib_files/solutions/ex06_csv_json.py
.venv/Scripts/python -m pytest chapters/ch26_exceptions_stdlib_files           # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch26_exceptions_stdlib_files  # your stubs
.venv/Scripts/python tools/run_all.py --chapter 26                             # regenerate outputs/
```

On Windows consoles set `PYTHONIOENCODING=utf-8` when running ex05 directly (it prints
non-ASCII text); `run_all.py` already does the equivalent.

Each solution docstring holds the full statement, approach ladder (with the cost of every rung),
hints and follow-ups; `exercises/` holds the same file with the ladder removed and bodies replaced
by `raise NotImplementedError("TODO")`. Provided helpers stay implemented in the stubs:
`_check` (ex04), the wrong-but-tempting rungs `count_lines_naive` (ex05), `split_naive` (ex06)
and `parse_line_split` (ex07), `record_call` (ex10), `write_files` and the `PACKAGE` sources
(ex11). In ex07 the compiled patterns are replaced by a never-matching placeholder for you to
write. With `TARGET=exercises`, three tests pass from the start because they check provided code
(`test_hierarchy_and_attributes`, `test_naive_split_breaks_on_quotes`,
`test_split_rung_accepts_garbage`); do not count them as progress.

Python 3.10+, except ex04: `ExceptionGroup` and `except*` need **3.11+** (the file does not
compile on 3.10 and its tests are skipped there). `add_note` (ex04) is also 3.11+.
