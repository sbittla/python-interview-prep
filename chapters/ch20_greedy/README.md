# Chapter 20 — Greedy (code)

Manuscript: `manuscript/ch20_greedy.md`. Standard library only.

| Id | Title | Tier | Pattern | Section |
|---|---|---|---|---|
| ex01 | Activity selection / fewest removals (+ counterexamples to earliest-start, shortest, fewest-conflicts rules) | ★ | sort by end, exchange argument | 20.1, 20.2 |
| ex02 | Jump Game I and II (DP rungs vs greedy reach / implicit BFS layers) | ★ | furthest reach | 20.3 |
| ex03 | Gas station on a circular route | ★ | restart after a negative prefix | 20.4 |
| ex04 | Candy distribution (fix-until-stable vs two passes) | ★ | two-pass greedy | 20.4 |
| ex05 | Partition labels | ★ | cut at last occurrence | 20.5 |
| ex06 | Reorganise string (permutations vs max-heap vs even/odd fill) | ◆ | max-heap + hold-out | 20.6 |
| ex07 | Task scheduler with cooldown (heap simulation vs frame formula) | ◆ | heap + cooldown queue | 20.6 |
| ex08 | Greedy vs DP: coin systems, fractional vs 0/1 knapsack | ★ | counterexample search | 20.7 |
| ex09 | Huffman coding (codes, encode/decode, merge-cost) | ○ | merge two smallest | 20.8 |
| ex10 | Practice set: minimum arrows, meeting rooms, boats | ◆ | sort + sweep / two pointers | 20.9 |

Suggested order: ex01 → ex02 → ex03, ex04 → ex05 → ex08 → ex06, ex07 → ex10 → ex09.

Every solution implements each approach-ladder rung; tests cross-check the fast rung against a
slower one (brute force, DP or simulation), mostly on seeded random inputs.

Related exercises elsewhere (not repeated here): non-overlapping intervals with closed/half-open
switch → Ch 17 ex08; coin change and knapsack DP → Ch 19 ex04; heap scheduling and meeting-room
assignment → Ch 15 ex07, ex09; Dijkstra and MST (greedy on graphs) → Ch 16 (§16.10, §16.16).

## Run

```bash
.venv/Scripts/python chapters/ch20_greedy/solutions/ex01_activity_selection.py   # one demo
.venv/Scripts/python tools/run_all.py --chapter 20                               # all demos -> outputs/
.venv/Scripts/python -m pytest chapters/ch20_greedy                              # tests vs solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch20_greedy             # tests vs your stubs
```
