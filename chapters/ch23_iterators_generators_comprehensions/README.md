# Chapter 23 — Iterators, Generators and Comprehensions

Manuscript: `manuscript/ch23_iterators_generators_comprehensions.md`. Standard library only.

| ID | Title | Tier | Pattern | Sections |
|---|---|---|---|---|
| ex01 | Comprehension workout: filter, dict, invert, transpose | ★ Core | list/dict/set comprehensions | 23.1, 23.2 |
| ex02 | Custom iterators: Countdown and a re-iterable StepRange | ★ Core | iterator protocol, iterable vs iterator | 23.3 |
| ex03 | Infinite generators: Fibonacci, primes, incremental sieve | ★ Core | generators + `islice` | 23.4 |
| ex04 | Flatten arbitrarily nested lists | ★ Core | `yield from`, stack of iterators | 23.5 |
| ex05 | Chunked iteration (`batched` before 3.12) | ★ Core | `islice` on a shared iterator | 23.7 |
| ex06 | Windowed iteration and moving average | ★ Core | `deque(maxlen)`, running sum | 23.6, 23.7 |
| ex07 | Generator pipeline over a log file | ★ Core | composable generator stages | 23.5, 23.8 |
| ex08 | itertools recipes: RLE, roundrobin, powerset | ◆ Extended | `groupby`, `accumulate`, `chain` | 23.7 |
| ex09 | Lazy vs eager: count the work | ★ Core | `next()`/`any()` short-circuit | 23.6 |
| ex10 | Generators that receive values: send, return, `yield from` | ◆ Extended | generator-based coroutine | 23.5 |
| ex11 | Lazily merge K sorted streams | ◆ Extended | generator + heap | 23.6, 23.7 |
| ex12 | A composable streaming pipeline (`Stream` class) | ◆ Extended | lazy method-chained stages | 23.8 |

## How to run

```bash
.venv/Scripts/python chapters/ch23_iterators_generators_comprehensions/solutions/ex04_flatten.py
.venv/Scripts/python -m pytest chapters/ch23_iterators_generators_comprehensions           # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch23_iterators_generators_comprehensions  # your stubs
.venv/Scripts/python tools/run_all.py --chapter 23                                         # regenerate outputs/
```

With `TARGET=exercises`, one test passes from the start (`test_ex12_streaming_pipeline.py::test_parse`)
because `parse` is a provided helper; do not count it as progress.

Each solution docstring holds the full statement, approach ladder, hints and follow-ups;
`exercises/` holds the same file with the ladder removed and bodies replaced by
`raise NotImplementedError("TODO")`. Provided helpers kept in the stubs: `StepRange.__repr__`
(ex02), `deeply_nested` (ex04), `Stream.__init__` and `parse` (ex12). A stubbed generator function
raises when *called*; once you add a `yield`, errors inside it surface only on the first `next()`.
ex07 and ex12 read `data/app.log` (23 valid records plus a comment, a blank and a corrupted line).
Python 3.10+ (`itertools.pairwise`, walrus operator); `itertools.batched` (3.12+) is mentioned but
not required.
