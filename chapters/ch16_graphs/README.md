# Chapter 16 — Graphs (code)

Manuscript: `manuscript/ch16_graphs.md`. Standard library only (`collections.deque`, `heapq`).

| Id | Title | Tier | Pattern | Section |
|---|---|---|---|---|
| ex01 | Representations: edge list ↔ adjacency list ↔ matrix; grid neighbours | ★ | build the graph first | 16.1 |
| ex02 | Connected components (brute BFS-per-node, recursive DFS, iterative DFS) | ★ | DFS + `seen` | 16.2 |
| ex03 | BFS shortest path with parent pointers; BFS layers | ★ | BFS, mark on enqueue | 16.3 |
| ex04 | Number of islands, labelled islands, flood fill (recursive vs iterative) | ★ | grid DFS/BFS | 16.4 |
| ex05 | Rotting oranges and distance to nearest 0 | ★ | multi-source BFS | 16.5 |
| ex06 | Bipartite check / two-colouring; possible bipartition | ★ | BFS colouring | 16.6 |
| ex07 | Cycle detection: undirected (parent, DSU) and directed (three colours, cycle path) | ★ | back edges | 16.7 |
| ex08 | Course schedule: Kahn's algorithm, DFS post-order, brute scan | ★ | topological sort | 16.8 |
| ex09 | Union-Find (rank + path halving): redundant edge, provinces, accounts merge; Kruskal and Prim MST | ★ | DSU; cut property | 16.9, 16.16 |
| ex10 | Dijkstra (heap and array), path reconstruction, network delay; Bellman-Ford, k-stops, Floyd-Warshall | ★ | relaxation | 16.10, 16.14, 16.15 |
| ex11 | Fewest crates to remove; fewest arrow changes | ◆ | 0-1 BFS | 16.11 |
| ex12 | Word ladder (BFS, bidirectional BFS, path) and clone graph | ◆ | implicit graph; meet in the middle; old→new map | 16.12, 16.13 |

Every test file cross-checks the optimal solution against a brute-force rung (or an independent
algorithm: Dijkstra vs Bellman-Ford vs Floyd-Warshall, 0-1 BFS vs Dijkstra, Kruskal vs Prim vs
subset enumeration) on seeded random graphs, and the iterative traversals are run on 50,000-node
paths or 300×300 grids, far beyond the recursion limit.

## Run

```bash
.venv/Scripts/python chapters/ch16_graphs/solutions/ex08_course_schedule.py  # one demo
.venv/Scripts/python tools/run_all.py --chapter 16                         # all demos -> outputs/
.venv/Scripts/python -m pytest chapters/ch16_graphs                        # tests vs solutions
TARGET=exercises .venv/Scripts/python -m pytest chapters/ch16_graphs       # tests vs your stubs
```
