# Chapter 31 — Testing, Debugging and Code Review Rounds

Manuscript: `manuscript/ch31_testing_debugging_code_review.md`. Standard library + `pytest` only
(property-based testing uses a seeded `random.Random`, not `hypothesis`).

| ID | Title | Tier | Pattern | Sections |
|---|---|---|---|---|
| ex01 | Duration parser with a pytest suite | ★ Core | parametrize + ids, `raises`, plain / yield / parametrised fixtures | 31.1 |
| ex02 | Designing test cases that catch real bugs | ★ Core | happy / edge / error tables, hand-made mutation check | 31.2 |
| ex03 | Property-style tests with a seeded generator | ◆ Extended | round-trip properties, biased generator, shrinking | 31.2 |
| ex04 | Mocking external calls with `unittest.mock` | ★ Core | `Mock(spec=)`, `side_effect`, `patch` where looked up, autospec | 31.3 |
| ex05 | Testable time and randomness via injection | ★ Core | injected clock, `FakeClock`, seeded jitter, bound defaults | 31.3 |
| ex06 | A debugging round: reproduce, isolate, fix, verify | ★ Core | oracle, delta debugging (ddmin), regression test | 31.4, 31.7 |
| ex07 | Debugging tools: logging, assertions, pdb, `breakpoint()` | ★ Core | captured logs, assert vs raise, scripted pdb, breakpoint hook | 31.5 |
| ex08 | Reading stack traces fast | ★ Core | last line first, deepest own frame, `from` vs context chains | 31.6 |
| ex09 | "Fix the bug" timed set (5 bugs) | ★ Core | failing case → root cause → one-line fix | 31.7 |
| ex10 | Diagnosing flaky tests | ◆ Extended | reruns, shuffled orders, polluter search, seeded env | 31.7 |
| ex11 | A code-review checklist you can run | ★ Core | `ast` smell finder, severity labels, comment critique | 31.8, 31.9 |
| ex12 | "Review this PR" timed exercise | ★ Core | run it, comment by severity, score vs planted defects, fix | 31.9, 31.10 |

## How to run

```bash
.venv/Scripts/python chapters/ch31_testing_debugging_code_review/solutions/ex06_debug_round.py
.venv/Scripts/python -m pytest chapters/ch31_testing_debugging_code_review            # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch31_testing_debugging_code_review   # your stubs
.venv/Scripts/python tools/run_all.py --chapter 31                                    # regenerate outputs/
```

ex01–ex05 contain their own pytest tests. `python solutions/exNN_*.py` runs that embedded suite
in-process through `ch31_testkit.py` (a helper, not an exercise) and prints one PASS/FAIL line per
test; `python -m pytest solutions/exNN_*.py` runs it directly. In the stubs that section is empty:
writing the tests is part of the exercise. `tests/` checks the functions themselves and never starts
a nested pytest run.

With `TARGET=exercises`, a few tests pass from the start because they check provided code, not
yours: `test_spec_rejects_typos` (ex04), `test_business_hours_boundaries` (ex10) and
`test_pr_is_actually_broken` (ex12). Do not count them as progress.

The deliberately broken code is kept in the stubs so you can study it: ex02's mutants, ex03's
`rle_decode_buggy`, ex06's `merge_intervals_buggy`, ex07's `apply_orders_buggy`, ex09's `*_buggy`
functions, ex10's flaky `SUITE`, ex11's `SNIPPET` and ex12's `PR_CODE` (with `data/ex12_orders.csv`).
Each solution docstring holds the full statement, approach ladder and follow-ups; `exercises/`
holds the same file with hints instead of the ladder. Python 3.10+; the pdb transcript in ex07 was
recorded on Python 3.13; its layout may differ slightly on other versions.
