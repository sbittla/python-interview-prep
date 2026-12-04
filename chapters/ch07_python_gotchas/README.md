# Chapter 07 — Python Gotchas and Interview Traps

Manuscript: `manuscript/ch07_python_gotchas.md`. Standard library only.

Every exercise is **find-and-fix**: the file ships a working `buggy_*` version (or `Buggy*` class)
that shows the trap, and you write the fixed function. Predict the buggy output before running it.

| # | Exercise | Tier | Pattern | Rungs implemented | Section |
|---|---|---|---|---|---|
| 01 | [Mutable default argument](solutions/ex01_mutable_default.py) | ★ | references | `tags=[]` → `None` sentinel | 7.1 |
| 02 | [Shallow copy of a nested config](solutions/ex02_shallow_copy.py) | ★ | references | `dict.copy()` → `deepcopy` | 7.2 |
| 03 | [Grid rows that move together](solutions/ex03_grid_rows.py) | ★ | references | `[[0]*n]*m` → comprehension | 7.3 |
| 04 | [Shopping carts that share items](solutions/ex04_class_variable.py) | ★ | references | class-body list → `__init__` state | 7.4 |
| 05 | [Late-binding lambdas, broken counter](solutions/ex05_late_binding.py) | ★ | scope | loop lambdas → `i=i`; `nonlocal` | 7.5 |
| 06 | [Equal points that cannot go in a set](solutions/ex06_eq_without_hash.py) | ★ | equality & hashing | `__eq__` only → `@dataclass(frozen=True)` | 7.7 |
| 07 | [Bills that never settle](solutions/ex07_float_equality.py) | ★ | numbers | float `==` → `isclose` + `fsum`; `Decimal` | 7.8 |
| 08 | [Rounding and negative division](solutions/ex08_rounding_and_division.py) | ★ | numbers | `round`, `//` → `ROUND_HALF_UP`, exact truncation | 7.9 |
| 09 | [Removing items while looping](solutions/ex09_mutate_while_iterating.py) | ★ | iteration | in-loop `remove`/`del` → rebuild, key snapshot | 7.11 |
| 10 | [Statistics from an exhausted iterator](solutions/ex10_exhausted_iterator.py) | ★ | iteration | multi-pass → one pass, O(1) space | 7.12 |
| 11 | [A primality test that gives up early](solutions/ex11_for_else_prime.py) | ★ | control flow | `if/else` return → `for … else` | 7.13 |
| 12 | [`defaultdict` phantom keys, `Counter` drops](solutions/ex12_collections_surprises.py) | ◆ | collections | `d[k]`, `c - d` → `.get`, `.subtract` | 7.14 |
| 13 | [Deduplication that gets slow](solutions/ex13_quadratic_membership.py) | ◆ | performance | list membership O(n²) → set O(n) | 7.16 |
| 14 | [Max-heap and tie-breaking bugs](solutions/ex14_heap_max_ties.py) | ★ | heaps | min-heap misuse → size-k heap; `(prio, seq, item)` | 7.20 |
| 15 | [Recursion that hits the limit](solutions/ex15_recursion_depth.py) | ★ | recursion | recursive walk → loop | 7.21 |
| 16 | [A leaderboard that crashes on `None`](solutions/ex16_sort_with_none.py) | ◆ | sorting | `key=score` → tuple key, two stable sorts, `cmp_to_key` | 7.19 |

Each test file checks the fix on edge cases (empty input, zero, negatives, huge ints, inputs deeper
than the recursion limit, seeded random cross-checks) and also asserts that the `buggy_*` version
really shows the trap.

## How to run

```bash
.venv/Scripts/python chapters/ch07_python_gotchas/solutions/ex08_rounding_and_division.py
.venv/Scripts/python -m pytest chapters/ch07_python_gotchas            # reference solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch07_python_gotchas  # your stubs
.venv/Scripts/python tools/run_all.py --chapter 07                      # regenerate outputs/
```

Work in `exercises/` (stubs raise `NotImplementedError` and carry hints instead of the approach
ladder); compare with `solutions/`; expected program output is in `outputs/`.
