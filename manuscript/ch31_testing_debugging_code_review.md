# Chapter 31. Testing, Debugging and Code Review Rounds

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 5–6 hours · **Prerequisites:** Chapters 7, 25

Practical rounds hand you code: "test this", "fix this test", "review this PR". Taught elsewhere: gotchas (Chapter 7), injected `sleep`/`clock` (§25.5),
`logging` setup (§26.8).

**Learning objectives**

- Write pytest suites (parametrise, fixtures, `raises`) whose cases provably catch bugs.
- Replace nondeterministic collaborators with injection, `Mock(spec=...)` and `patch`.
- Run a debugging round with logs, asserts, pdb and tracebacks; diagnose flaky tests.
- Review code by severity with specific, kind, actionable comments.

> **Recognise it**
>
> | You hear / see | Reach for |
> |---|---|
> | "how would you test this?" | case table: happy, edge, error, property |
> | network, clock, randomness | inject; `Mock(spec=)`; `patch` at the edge |
> | failing test, big failing input | reproduce, shrink (ddmin), minimal fix |
> | "CI fails sometimes" | rerun alone vs reorder |
> | "review this PR" | run it; correctness → safety → complexity → readability |

## 31.1 Writing tests with `pytest`: fixtures, parametrisation

A test is a `test_*` function with plain `assert`s (pytest shows both sides on failure).
`parametrize` runs one body over a table with readable `id`s; `pytest.raises(E, match=...)`
checks error and message. A **fixture** is built fresh for each test that names it; code after
`yield` is teardown, run even if the test fails.

```python
import pytest

def mean(xs):
    if not xs:
        raise ValueError("mean of empty list")
    return sum(xs) / len(xs)

@pytest.mark.parametrize("xs, expected", [
    pytest.param([4], 4.0, id="one-item"),
    pytest.param([1, 2], 1.5, id="non-integer"),
    pytest.param([-1, 1], 0.0, id="cancels-out"),
])
def test_mean(xs, expected):
    assert mean(xs) == expected

def test_empty_raises():
    with pytest.raises(ValueError, match="empty"):
        mean([])

@pytest.fixture
def scores_file(tmp_path):          # tmp_path is a built-in fixture
    path = tmp_path / "scores.txt"
    path.write_text("3\n4\n5\n")
    yield path                      # the test body runs here
    path.unlink()                   # teardown: runs even if the test fails

def test_mean_from_file(scores_file):
    assert mean([int(x) for x in scores_file.read_text().split()]) == 4.0
```

`python -m pytest test_mean.py -v --no-header` (timing elided; varies per run):

```text
============================= test session starts =============================
collecting ... collected 5 items

test_mean.py::test_mean[one-item] PASSED                                 [ 20%]
test_mean.py::test_mean[non-integer] PASSED                              [ 40%]
test_mean.py::test_mean[cancels-out] PASSED                              [ 60%]
test_mean.py::test_empty_raises PASSED                                   [ 80%]
test_mean.py::test_mean_from_file PASSED                                 [100%]

============================== 5 passed in …s ==============================
```

Scopes: `function` (default), `class`, `module`, `package`, `session`; wider scopes share
state. `monkeypatch.setattr(obj, "name", fake)` is undone after each test. *Wrong-but-tempting:*
one test looping over cases (the first failure hides the rest).

## 31.2 Designing test cases: happy path, edge, error, property-style

**Worked problem (ex02): prove your test table is good.** `chunk(items, size)` splits a sequence
into lists of `size`; `size` must be an int ≥ 1, not `bool`.

- *Rung 1:* one example test: nearly every bug survives.
- *Rung 2:* a happy-path table: never tries empty input or `size < 1`.
- *Rung 3:* happy, edge and error tables, **mutation-checked**: each planted bug must fail some
  row. O(cases × mutants × n). Why move up: a test is worth what it catches.

ex02 plants five mutants and records which table catches each:

```text
Mutation check (which test category kills each planted bug):
  drop_last_chunk        killed by happy, edge
  no_validation          killed by error
  drop_partial           killed by happy, edge
  short_input_shortcut   killed by edge
  accepts_floats         killed by error
  a happy-path-only suite would kill 2/5 mutants
```

→ repo: `chapters/ch31_testing_debugging_code_review/solutions/ex02_test_case_design.py`

*Edge checklist:* empty; one item; size 1, = len, > len; zero and negative; input not mutated.
*Wrong-but-tempting:* `isinstance(size, int)` alone (accepts `True`); expected values computed
by a copy of the code under test (it shares the bugs).

**Property-style tests (ex03).** Assert what holds for *every* input (round trip, invariants,
brute-force oracle) over inputs from `random.Random(seed)`, biased to risky shapes: ex03's decoder
fails only on runs ≥ 10, and a shrinker reduces the failure to `"a" * 10`. (`hypothesis`
automates this.)

## 31.3 Mocking and dependency injection (`unittest.mock`)

**Inject** what tests cannot control (network, clock, randomness) as parameters with production
defaults; `patch` only the edge you cannot change.

**Worked problem (ex04): test a heat-alert job without a network.** Alert on-call for each city
at or above a threshold; a `ConnectionError` reports the city as unavailable and the job goes on.

- *Rung 1:* call the real API: slow, flaky, no outages on demand.
- *Rung 2:* `patch` every collaborator by dotted path: couples tests to import layout.
- *Rung 3:* inject `get_temp` and `notifier` (fakes or `Mock`s); patch only `urlopen`. O(1)
  setup per test. Why move up: tests read like the spec and survive refactors.

```python
from unittest.mock import Mock, call

class EmailNotifier:                      # production class: would talk to SMTP
    def send(self, to, message): ...

def check_heat_alerts(cities, get_temp, notifier, threshold=35.0):
    alerts = []
    for city in cities:
        try:
            temp = get_temp(city)          # injected: real API in prod, fake in tests
        except ConnectionError:
            alerts.append(f"{city}: unavailable")
            continue
        if temp >= threshold:
            notifier.send("oncall@example.com", f"Heat alert: {city} at {temp:.1f}C")
            alerts.append(city)
    return alerts

notifier = Mock(spec=EmailNotifier)        # spec: only real attributes exist
get_temp = Mock(side_effect=[38.0, ConnectionError("timeout"), 9.0])  # one per call
print(check_heat_alerts(["Pune", "Lima", "Oslo"], get_temp, notifier))
assert notifier.send.call_args_list == [call("oncall@example.com", "Heat alert: Pune at 38.0C")]
```

```text
['Pune', 'Lima: unavailable']
```

**Patch where the name is looked up:** after `from urllib.request import urlopen` in `app.py`,
patch `app.urlopen`. *Wrong-but-tempting:* a bare `Mock()` (`notifier.sned(...)` passes silently); asserting `.called`
instead of exact `call(...)`s; patching `time.monotonic` when the code bound it as a default
argument (the patch never arrives; ex05 injects a `FakeClock`). `Mock(spec=)` checks attribute
names, not call signatures; `create_autospec` checks both.
*Edge checklist:* every call fails; empty city list; temperature exactly at the threshold.
*Follow-up:* per-city retries (inject the policy, §25.5).
→ repo: `chapters/ch31_testing_debugging_code_review/solutions/ex04_mocking_unittest_mock.py`

## 31.4 Debugging round format: reproduce → isolate → fix → verify

**Reproduce** (a failing test: "first I'll make it fail on demand") → **isolate** (shrink the
input, bisect commits, one hypothesis) → **fix** the root cause minimally → **verify** (new test
and old suite pass).

**Worked problem (ex06): merged intervals lose bookings.** You get the failing input.

- *Rung 1:* print everything and stare: O(n) per try; risks patching a symptom.
- *Rung 2:* manual bisection: O(log n) rounds, but stalls when the failure needs both halves.
- *Rung 3:* **delta debugging (ddmin)**: remove chunks of size len/2, len/4, …, keeping any removal
  that still fails. O(n²) test runs worst case, usually far fewer; the result is 1-minimal.
  Why move up: it never gets stuck, and the minimal case names the bug.

```python
def merge_buggy(intervals):
    merged = []
    for s, e in sorted(intervals):
        if merged and s <= merged[-1][1]:
            merged[-1][1] = e                     # the bug
        else:
            merged.append([s, e])
    return [tuple(m) for m in merged]

def covered(intervals):                       # oracle: the set of covered half-points
    return {x / 2 for s, e in intervals for x in range(2 * s, 2 * e + 1)}

def fails(case):
    return covered(merge_buggy(case)) != covered(case)

def ddmin(items, fails):
    n = 2
    while len(items) >= 2:
        size = len(items) // n
        for start in range(0, len(items), size):
            rest = items[:start] + items[start + size:]
            if rest and fails(rest):          # this chunk was not needed
                items, n = rest, max(n - 1, 2)
                break
        else:
            if n >= len(items):
                break                         # 1-minimal: every single removal passes
            n = min(2 * n, len(items))
    return items

report = [(40, 45), (3, 5), (50, 52), (1, 2), (8, 9), (70, 75), (71, 72)]
print("reproduced:", fails(report))
small = ddmin(report, fails)
print("minimal:", small, "->", merge_buggy(small))
```

```text
reproduced: True
minimal: [(70, 75), (71, 72)] -> [(70, 72)]
```

A contained interval shrinks the merge: fix with `max(merged[-1][1], e)`, then verify with the
minimal case as a regression test plus seeded random inputs against the oracle.
→ repo: `chapters/ch31_testing_debugging_code_review/solutions/ex06_debug_round.py`
*Edge checklist:* empty input; one interval; touching `(1, 2), (2, 4)`; duplicates; unsorted.
*Follow-up:* half-open intervals (touching ones must not merge).
*Wrong-but-tempting:* special-casing `(70, 75)`; fixing before the test fails.

## 31.5 Using `pdb`, `breakpoint()`, logging and assertions

| Tool | Use it for | Watch out |
|---|---|---|
| `logging` | a trail through the run; levels on demand | lazy `log.debug("%s", x)` args |
| `assert` | internal invariants | `python -O` strips them: never validate input |
| `breakpoint()` | stop and inspect | `PYTHONBREAKPOINT=0` disables it |
| `pdb` | `n`, `s`, `c`, `p expr`, `w`, `u`/`d` | `pdb.post_mortem()` after a crash |

```python
import logging, sys

logging.basicConfig(stream=sys.stdout, level=logging.DEBUG,
                    format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("inventory")

def apply_orders(stock, orders):
    stock = dict(stock)
    for i, (item, qty) in enumerate(orders):
        if qty > stock.get(item, 0):              # input check: raise
            raise ValueError(f"order {i}: not enough {item}")
        stock[item] -= qty
        log.debug("order %d: %s -> %d left", i, item, stock[item])  # lazy % args
        breakpoint()                              # pdb, or our hook
    assert all(v >= 0 for v in stock.values())    # invariant: stripped by python -O
    return stock

stops = []
sys.breakpointhook = lambda: stops.append(dict(sys._getframe(1).f_locals))
print(apply_orders({"pen": 3}, [("pen", 1), ("pen", 2)]))
print([(s["i"], s["item"]) for s in stops])
```

```text
DEBUG inventory: order 0: pen -> 2 left
DEBUG inventory: order 1: pen -> 0 left
{'pen': 0}
[(0, 'pen'), (1, 'pen')]
```

`breakpoint()` calls `sys.breakpointhook`, here a recorder; ex07 also scripts `pdb.Pdb`.
*Wrong-but-tempting:* `assert` for input checks; f-strings in debug logs (built even when off).

## 31.6 Reading stack traces fast

A real Python 3.13 traceback:

```text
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
```

1. **Last line first:** type and message: a dict lacks the key `'price'`.
2. **Walk up to the deepest frame in your code:** `pricing.py:5`. `^` marks the failing part:
   `["price"]`, not `["sku"]` (markers since 3.11; the `~`/`^` split on calls is 3.13+).
3. **Check the chain:** "…was the direct cause…" comes from `raise … from`; "During handling…"
   means an exception raised inside an `except` (a bug there, or a re-raise missing `from`).
   The first block printed is where it started.
4. One hypothesis, then test it. *Wrong-but-tempting:* "fixing" the library's bottom frame.

## 31.7 "Fix the bug" timed exercises

| ex09 bug | Failing input | Root cause → fix |
|---|---|---|
| binary search | `([1, 3, 5], 6)` → `IndexError` | `hi = len(xs)` with `lo <= hi` → `len(xs) - 1` |
| `add_tag(t, tags=[])` | 2nd call → `['a', 'b']` | shared default (→ §7.1) → `None` |
| window sums | `([1, 2, 3, 4], 2)` → `[3, 5]` | `range(k, len(xs) - 1)` → `len(xs)` |
| drop negatives | `[-1, -2, 3]` → `[-2, 3]` | `remove` while iterating (→ §7.11) → rebuild |
| anagram | `("aab", "abb")` → `True` | `set` drops counts → `Counter` |

**Flaky tests (ex10).** Fails *alone* sometimes → randomness or time: rerun with seeds and a
fake clock. Fails only *in some orders* → shared state: shuffle, then run `[p, victim]` for each
`p`. Fix: reset state, seed, inject the clock. *Wrong-but-tempting:* retries or `sleep`.

## 31.8 Code review round: what to look for (correctness, complexity, readability, safety)

Run the code if you can, then review in this order:

| Pass | Look for |
|---|---|
| Correctness | spec mismatch, off-by-one, empty input, mutable defaults, swallowed errors |
| Safety | `eval`, SQL string formatting, unclosed files, secrets in logs |
| Complexity | `x in list` / `pop(0)` in a loop, whole file in memory |
| Readability | names (`l`, `d`), `range(len(xs))`, `== None`, missing tests |

ex11 turns each row into an `ast` check. *Wrong-but-tempting:* starting with style.

## 31.9 Giving review feedback constructively

A comment = **label** + **what** + **why** + **suggestion or question**. Labels: `blocking`,
`should-fix`, `nit`, `question`, `praise`.

| Instead of | Write |
|---|---|
| "Obviously wrong, you forgot the empty case." | "[blocking] `max(xs)` raises on `[]`, which the API allows. Return `None`?" |

Address the code, not the person; name one thing done well (ex11 checks comments). *Wrong-but-tempting:* a bare "LGTM", or ten nits and no blocker.

## 31.10 "Review this PR" timed exercises

**Worked problem (ex12): 20 minutes on `top_spenders(path, n)`:** the `n` biggest total
spenders in a `customer,amount` CSV, biggest first.

```python
def top_spenders(path, n):
    f = open(path)
    l = []
    d = {}
    for row in f.readlines():
        try:
            c, amount = row.strip().split(",")
            amount = float(amount)
        except:
            pass
        if c not in l:
            l.append(c)
        d[c] = amount
    l.sort(key=lambda c: d[c])
    return [(c, d[c]) for c in l[:n]]

import os, tempfile
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "orders.csv")
    with open(path, "w") as out:
        out.write("ana,30\nben,12.5\nana,20\ncho,45\nben,40\n")
    print(top_spenders(path, 2))
```

```text
[('ana', 20.0), ('ben', 40.0)]
```

- *Rung 1:* comment on what you see first (names): time goes on nits.
- *Rung 2:* run it on hand-checkable input: expected ben 52.5, ana 50.
- *Rung 3:* run it, then sweep §31.8 in order with severity labels. Why: blockers first.

Comments (PR line numbers):

1. `[blocking]` 13: `d[c] = amount` overwrites; use `d[c] = d.get(c, 0) + amount`.
2. `[blocking]` 14: ascending sort returns the smallest spenders; sort by `(-total, name)`.
3. `[blocking]` 9: `except: pass` keeps the row, so a header leaves `amount` a string and the
   sort raises `TypeError`. Catch `ValueError`, record the row, `continue`.
4. `[should-fix]` 2: no `with`, whole file read into memory; use `with` and `csv.reader`.
5. `[should-fix]` 11: `c not in l` is O(customers) per row; the dict keys suffice.
6. `[nit]` 3: `customers`/`totals`. `[question]`: float money or `Decimal`?

Fix: one O(rows) pass, then `heapq.nsmallest` on `(-total, name)`, O(c log n); report skipped rows.
→ repo: `chapters/ch31_testing_debugging_code_review/solutions/ex12_review_this_pr.py`
*Edge checklist:* header row; malformed row; `n = 0` or `n >` customers; ties.
*Follow-ups:* 10⁷ rows (stream); money as `Decimal`.
*Wrong-but-tempting:* rewriting it all; approving because it ran.

## Interviewer's view

- **Process:** a failing test before the fix; one hypothesis at a time.
- **Coverage:** edge and error cases unprompted; tests shown able to fail.
- **Design:** injected clock, randomness and I/O rather than patching everything.
- **Review:** blockers first; labelled, reasoned, kind comments. Penalised: edits until green.

## Exercises

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Duration parser + pytest suite | ★ | fixtures |
| ex02 | Test cases that catch bugs | ★ | mutation check |
| ex03 | Seeded property tests | ◆ | shrinking |
| ex04 | Mocking external calls | ★ | `Mock`, `patch` |
| ex05 | Injected clock, randomness | ★ | `FakeClock` |
| ex06 | Debugging round | ★ | oracle, ddmin |
| ex07 | logging, assert, pdb | ★ | observe state |
| ex08 | Reading stack traces | ★ | chains |
| ex09 | Fix-the-bug set | ★ | minimal fix |
| ex10 | Flaky-test diagnosis | ◆ | polluter search |
| ex11 | Runnable review checklist | ★ | `ast` |
| ex12 | Review this PR | ★ | severity order |

## Checkpoint quiz

1. What runs after `yield` in a fixture, and when?
2. Why must input validation not use `assert`?
3. `app.py` does `from api import fetch`. What do you patch?
4. A test fails in CI, never alone. Suspect and tool?
5. In a chained traceback, which block shows where the problem started?

<details>
<summary>Answers</summary>

1. Teardown, after the test, even if it failed.
2. `python -O` strips asserts; raise `ValueError` instead.
3. `app.fetch`, where the name is looked up.
4. Shared state from an earlier test; shuffle orders, then try `[p, victim]` pairs.
5. The first block printed.

</details>

## Summary card

- pytest: `parametrize` + ids, `raises(match=)`, fixtures (`yield` = teardown).
- Cases: happy, edge, error, property; prove them with mutants. Inject; patch where looked up.
- Debug: reproduce → isolate (ddmin) → fix → regression test; `assert` only for invariants.
- Tracebacks: last line, own frame, chain. Review: correctness first; label + why + suggestion.
