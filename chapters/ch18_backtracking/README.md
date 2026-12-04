# Chapter 18 — Backtracking (code)

Manuscript: `manuscript/ch18_backtracking.md`. Standard library only.

| Id | Title | Tier | Pattern | Section |
|---|---|---|---|---|
| ex01 | Subsets (power set) + recursion-tree trace | ★ | start index; every node is an answer | 18.1, 18.2 |
| ex02 | Subsets with duplicates | ★ | sort, skip equal siblings (`i > start`) | 18.2 |
| ex03 | Permutations: `used[]` and in-place swap variants + trace | ★ | loop from 0, leaves are answers | 18.3 |
| ex04 | Permutations with duplicates (sorted skip and `Counter`) | ★ | `not used[i-1]` skip | 18.3 |
| ex05 | Combinations n choose k, with/without bound pruning (call counts) | ★ | start index + remaining-slots bound | 18.4, 18.8 |
| ex06 | Combination sum (reuse allowed) | ★ | recurse with `i`; sorted `break` | 18.4, 18.8 |
| ex07 | Combination sum II (each item once, duplicates in input) | ★ | skip siblings + `break`; recurse with `i + 1` | 18.4 |
| ex08 | Palindrome partitioning | ★ | choose the next cut; O(1) palindrome table | 18.5 |
| ex09 | Generate parentheses | ★ | validity counters, no dead ends | 18.5 |
| ex10 | Word search in a grid | ★ | grid DFS, mark / restore; letter-count and rare-end pruning | 18.6, 18.8 |
| ex11 | N-Queens: boards, bitmask count, decision-tree trace | ★ | one row per level, O(1) conflict sets | 18.7 |
| ex12 | Sudoku solver | ◆ | constraint backtracking + most-constrained cell (MRV) | 18.9 |

Every solution implements each rung of its approach ladder (`brute_force`, any intermediate rung,
`solve`); tests compare the rungs against each other or against `itertools`, several on seeded
random inputs, and check that shared state (the grid, the input list) is restored.

Related exercises elsewhere (not repeated here):
- Many words in one grid (trie + backtracking): `chapters/ch17_tries_intervals/solutions/ex04_word_search_ii.py`.
- Counting instead of listing (coin change, palindrome cuts) is DP: Chapter 19.
- Recursion and backtracking problems 099–106 in the Chapter 45 problem bank.

## Run

```bash
.venv/Scripts/python chapters/ch18_backtracking/solutions/ex11_n_queens.py   # one demo
.venv/Scripts/python tools/run_all.py --chapter 18                           # all demos -> outputs/
.venv/Scripts/python -m pytest chapters/ch18_backtracking                    # tests vs solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch18_backtracking   # tests vs your stubs
```
