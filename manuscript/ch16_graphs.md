# Chapter 16. Graphs

Tier ★ Core · Tracks S, M, L · Study time ≈ 9 h · Prerequisites: Ch 6 (`deque`, `defaultdict`), Ch 12 (stacks, queues), Ch 14 (recursion, BFS on trees), Ch 15 (`heapq`)

**Learning objectives**

- Turn any input (edges, matrix, grid, word list) into an adjacency list, or traverse it implicitly.
- Write iterative DFS and BFS from memory, with multi-source, 0-1 and bidirectional BFS variants.
- Detect cycles, two-colour a graph, topologically sort a DAG; implement Union-Find.
- Run Dijkstra with `heapq`; know when Bellman-Ford, Floyd-Warshall or an MST is the question.

> **Recognise it**
>
> | Signal in the prompt | Reach for |
> |---|---|
> | "connected", "groups", "regions", "islands", "provinces" | DFS/BFS components (16.2, 16.4) or Union-Find (16.9) |
> | "fewest moves / steps", every move costs the same | BFS (16.3) |
> | "all sources spread at once", "distance to nearest X" | multi-source BFS (16.5) |
> | "split into two groups", "no two adjacent alike" | bipartite colouring (16.6) |
> | "prerequisites", "dependencies", "build order", "deadlock" | topological sort / cycle detection (16.7, 16.8) |
> | edges arrive one at a time; "redundant edge"; "merge accounts" | Union-Find (16.9) |
> | weighted edges ≥ 0, "cheapest", "fastest" | Dijkstra (16.10); weights only 0/1 → 0-1 BFS (16.11) |
> | negative weights, "at most k stops" / all pairs, small n | Bellman-Ford (16.14) / Floyd-Warshall (16.15) |
> | "connect everything at minimum total cost" | MST (16.16) |

Every listing runs as-is; the repo adds brute-force rungs, traces and tests. V nodes, E edges;
grids are R × C.

## 16.1 Representations: adjacency list, matrix, edge list, implicit grids

| Form | Memory | "Is u–v an edge?" | Neighbours of u | Use when |
|---|---|---|---|---|
| edge list `[(u, v), ...]` | O(E) | O(E) | O(E) | input format; Kruskal, Bellman-Ford |
| adjacency matrix | O(V²) | O(1) | O(V) | dense graphs, Floyd-Warshall |
| adjacency list | O(V + E) | O(degree) | O(degree) | **default** for DFS/BFS/Dijkstra |
| implicit (grid, word variants) | none built | computed | computed | grids, puzzles, state spaces |

```python
from collections import defaultdict

def build(n, edges, directed=False):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
        if not directed:
            adj[v].append(u)                  # undirected: both directions
    return {u: adj[u] for u in range(n)}      # keep isolated nodes

print(build(5, [(0, 1), (0, 2), (1, 2), (2, 3)]))
```

```text
{0: [1, 2], 1: [0, 2], 2: [0, 1, 3], 3: [2], 4: []}
```

On a grid, a cell is a node; neighbours come from a `DIRS` list of four offsets plus the check
`0 <= nr < R and 0 <= nc < C`, with no adjacency list built. Weighted edges: `(neighbour, weight)`.
→ repo: `chapters/ch16_graphs/solutions/ex01_representations.py`

## 16.2 DFS: recursive and iterative; connected components

DFS goes deep first, using the call stack or an explicit list. With a `seen` structure each node
and edge is handled O(1) times: **O(V + E) time, O(V) space**. An outer loop over all nodes starts
a new component at every unseen node, so isolated nodes count too.

```python
def components(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, comps = [False] * n, []
    for s in range(n):
        if seen[s]:
            continue
        seen[s], stack, comp = True, [s], []
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True            # mark on push: each node pushed once
                    stack.append(v)
        comps.append(sorted(comp))
    return comps

print(components(6, [(0, 1), (2, 3), (3, 4), (4, 2)]))
print(len(components(50_000, [(i, i + 1) for i in range(49_999)])))
```

```text
[[0, 1], [2, 3, 4], [5]]
1
```

The recursive version is five lines, but its depth equals the path length and CPython's default
limit is 1,000 frames (→ §7.21): the repo's 5,000-node path raises `RecursionError`.
Mark-on-push visits every node, but **not** in recursive-DFS order: fine for components, wrong
when you need "finished" times (16.7, 16.8); there, push `(node, iterator)` pairs (`find_cycle`).
→ repo: `chapters/ch16_graphs/solutions/ex02_connected_components.py`

## 16.3 BFS and shortest path in unweighted graphs

BFS pops nodes in order of distance: all nodes at distance d leave the queue before any at d + 1.
So the **first** time a node is reached is via a shortest path (fewest edges). Store a parent per
node, not a whole path per queue entry (that copies O(V) per push).

```python
from collections import deque

def shortest_path(adj, src, dst):
    parent = {src: None}                      # doubles as the visited set
    q = deque([src])
    while q:
        u = q.popleft()
        if u == dst:
            break
        for v in adj.get(u, []):
            if v not in parent:               # mark when ENQUEUED
                parent[v] = u
                q.append(v)
    if dst not in parent:
        return []
    path = []
    while dst is not None:
        path.append(dst)
        dst = parent[dst]
    return path[::-1]

#   A --- B --- E --- G
#   |     |     |
#   C --- D --- F
adj = {"A": ["B", "C"], "B": ["A", "D", "E"], "C": ["A", "D"], "D": ["B", "C", "F"],
       "E": ["B", "F", "G"], "F": ["D", "E"], "G": ["E"], "Z": []}
print(shortest_path(adj, "C", "G"), shortest_path(adj, "A", "Z"))
```

```text
['C', 'A', 'B', 'E', 'G'] []
```

O(V + E) time, O(V) space. Marking when *dequeued* lets a node enter the queue once per incoming
edge (O(E) entries); `list.pop(0)` makes it O(V²). "By level": process `len(q)` items per round
(→ §14.6). DFS does **not** give shortest paths.
→ repo: `chapters/ch16_graphs/solutions/ex03_bfs_shortest_path.py`

## 16.4 Grid BFS/DFS: flood fill, number of islands

### Worked problem 1 — number of islands (ex04)

*A map is a list of strings of '1' (land) and '0' (water). Count the islands: maximal groups of
land joined up, down, left or right. Do not modify the input.*

| Rung | Idea | Time / space | Why move up |
|---|---|---|---|
| 1 | BFS from **every** land cell, store each island as a `frozenset`, count distinct sets | O((RC)²) | each island re-explored once per cell |
| 2 | Scan row-major; each unseen '1' starts a recursive DFS that marks its island | O(RC), O(RC) stack | 300×300 of land recurses 90,000 deep |
| 3 | Same scan, iterative stack, mark on push | O(RC), O(RC) | — |

```python
def num_islands(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen = [[False] * cols for _ in range(rows)]
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1" or seen[r][c]:
                continue
            count += 1                        # new island: sink all of it
            seen[r][c] = True
            stack = [(r, c)]
            while stack:
                cr, cc = stack.pop()
                for nr, nc in ((cr - 1, cc), (cr + 1, cc), (cr, cc - 1), (cr, cc + 1)):
                    if (0 <= nr < rows and 0 <= nc < cols
                            and grid[nr][nc] == "1" and not seen[nr][nc]):
                        seen[nr][nc] = True
                        stack.append((nr, nc))
    return count

grid = ["11000",
        "11010",
        "00100",
        "00011",
        "10011"]
print(num_islands(grid), num_islands([]), num_islands(["101", "010", "101"]),
      num_islands(["1" * 300] * 300))
```

```text
5 0 5 1
```

**Wrong-but-tempting.** (1) Diagonal neighbours (`101/010/101` has 5 islands, not 1). (2) Marking
on pop: a cell is pushed once per land neighbour. (3) Silently overwriting the caller's grid with
'0' instead of a `seen` matrix. (4) Recursive sink on a large grid. **Edge cases:** empty grid,
all water, all land, one cell, a land ring around a lake (one island).

**Flood fill** is the same loop from one cell, with the new colour as the "seen" mark; if it
equals the old colour return at once, or the `== old` test re-pushes cells forever. Follow-ups:
max area, distinct shapes (normalise relative coordinates), islands added online (16.9),
enclosed regions (flood from the border first).
→ repo: `chapters/ch16_graphs/solutions/ex04_number_of_islands.py`

## 16.5 Multi-source BFS (rotting oranges, distance to nearest)

When many sources spread at once, seed the queue with **all** of them at distance 0: BFS from
a virtual source joined to each by a 0-length edge. One pass is O(RC); one BFS per source, O(k·RC).

```python
from collections import deque

def rotting_minutes(grid):
    g = [row[:] for row in grid]
    rows, cols = len(g), len(g[0])
    q = deque((r, c) for r in range(rows) for c in range(cols) if g[r][c] == 2)
    fresh = sum(row.count(1) for row in g)
    minutes = 0
    while q and fresh:
        minutes += 1
        for _ in range(len(q)):               # one BFS layer = one minute
            r, c = q.popleft()
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == 1:
                    g[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc))
    return -1 if fresh else minutes

print(rotting_minutes([[2, 1, 1], [1, 1, 0], [0, 1, 1]]),
      rotting_minutes([[2, 1, 1], [0, 1, 1], [1, 0, 1]]), rotting_minutes([[0, 2]]))
```

```text
4 -1 0
```

`while q and fresh` stops before an extra empty minute is counted. "Distance to the nearest 0"
seeds every 0 and uses a `dist` grid of −1 as "unseen". Not multi-source: "minimum *total*
distance to all buildings" needs one BFS per building.
→ repo: `chapters/ch16_graphs/solutions/ex05_multi_source_bfs.py`

## 16.6 Bipartite check / graph colouring

A graph is bipartite (two-colourable) iff it has no odd cycle. BFS from each uncoloured node,
give neighbours the opposite colour; an edge between equal colours is the odd cycle. O(V + E).

```python
from collections import deque

def two_colour(adj):
    colour = [-1] * len(adj)
    for s in range(len(adj)):                 # every component
        if colour[s] != -1:
            continue
        colour[s], q = 0, deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if colour[v] == -1:
                    colour[v] = 1 - colour[u]
                    q.append(v)
                elif colour[v] == colour[u]:
                    return None               # odd cycle
    return colour

print(two_colour([[1, 3], [0, 2], [1, 3], [0, 2]]), two_colour([[1], [0], [3, 4], [2, 4], [2, 3]]))
```

```text
[0, 1, 0, 1] None
```

The second graph fails in its *second* component: starting only from node 0 is the classic bug.
Two colours are linear (one forces the rest); k-colourability for k ≥ 3 is NP-complete, so offer
backtracking (→ §18.1).
→ repo: `chapters/ch16_graphs/solutions/ex06_bipartite.py`

## 16.7 Cycle detection: undirected and directed

**Undirected:** in DFS, any already-seen neighbour other than the node you came from closes a
cycle (pass the parent along). Or Union-Find: an edge whose ends are already connected (16.9).

**Directed** needs three states. "Seen before" is not enough: in the diamond 0→1, 0→2, 1→3,
2→3 node 3 is reached twice with no cycle. A cycle is an edge into a node that is **still on the
current path** (GRAY), not one that is finished (BLACK).

```python
WHITE, GRAY, BLACK = 0, 1, 2

def has_cycle(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    state = [WHITE] * n

    def dfs(u):
        state[u] = GRAY                       # on the current path
        for v in adj[u]:
            if state[v] == GRAY or (state[v] == WHITE and dfs(v)):
                return True                   # back edge found
        state[u] = BLACK                      # finished: safe to reach again
        return False

    return any(state[u] == WHITE and dfs(u) for u in range(n))

diamond = [(0, 1), (0, 2), (1, 3), (2, 3)]
print(has_cycle(4, diamond), has_cycle(4, diamond + [(3, 0)]), has_cycle(2, [(1, 1)]))
```

```text
False True True
```

O(V + E), V-deep recursion; the repo's iterative `find_cycle` pushes `(node, iterator)` pairs,
returning the cycle. Kahn's algorithm (16.8) is the BFS alternative.
→ repo: `chapters/ch16_graphs/solutions/ex07_cycle_detection.py`

## 16.8 Topological sort: Kahn's algorithm and DFS (course schedule)

### Worked problem 2 — course schedule (ex08)

*Courses 0..n−1; a pair (c, b) means b must be taken before c. Return a valid order, or [] if
none exists.* Model each pair as the edge **b → c**; a topological order lists every edge's tail
before its head, and exists iff the graph is a DAG.

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| 1 | Repeatedly scan for a course whose prerequisites are all taken | O(V·(V + E)) | full rescan per course |
| 2 | Three-colour DFS (16.7); append each node when finished; reverse | O(V + E), V-deep recursion | recursion limit; order less intuitive |
| 3 | **Kahn:** queue all in-degree-0 nodes; pop, append, decrement successors; enqueue new zeros | O(V + E), iterative | — |

```python
from collections import deque

def course_order(n, prereqs):
    adj, indeg = [[] for _ in range(n)], [0] * n
    for course, before in prereqs:
        adj[before].append(course)            # edge: before -> course
        indeg[course] += 1
    q = deque(u for u in range(n) if indeg[u] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1                     # "remove" edge u -> v
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []   # leftovers sit on a cycle

pre = [(1, 0), (2, 0), (3, 1), (3, 2), (4, 3), (5, 3)]
print(course_order(6, pre), course_order(3, [(0, 1), (1, 2), (2, 0)]), course_order(3, []))
```

```text
[0, 1, 2, 3, 4, 5] [] [0, 1, 2]
```

The repo prints the in-degree trace; its first steps on `pre`:

```text
  start   indeg=[0, 1, 1, 2, 1, 1] queue=[0]
  pop 0   indeg=[0, 0, 0, 2, 1, 1] queue=[1, 2]
  pop 1   indeg=[0, 0, 0, 1, 1, 1] queue=[2]
  pop 2   indeg=[0, 0, 0, 0, 1, 1] queue=[3]
```

Cycle detection is free: nodes on or behind a cycle never reach in-degree 0. **Wrong-but-
tempting:** reversed edges (the order comes out *backwards*); returning a partial order on a
cycle; DFS appending on entry instead of on finish. **Follow-ups:** minimum semesters = number of
Kahn layers; smallest lexicographic order = `heapq` for `deque`; alien dictionary = an edge from
the first differing letter of adjacent words; longest path in a DAG = DP in topological order.
→ repo: `chapters/ch16_graphs/solutions/ex08_course_schedule.py`

## 16.9 Union-Find / DSU with path compression and union by rank

Union-Find keeps disjoint sets as trees of parent pointers: `find` returns the root, `union`
links two roots. It answers "connected?" while edges keep arriving, which a one-off DFS cannot.

### Worked problem 3 — redundant connection (ex09)

*A tree on nodes 1..n got one extra edge. Return the edge (last in input order) whose removal
leaves a tree.*

| Rung | Idea | Cost per op | Why move up |
|---|---|---|---|
| 1 | Try deleting each edge and check the rest is a tree | O(n) per check, O(n²) | rebuilds per candidate |
| 2 | Quick-union: parent pointers, link roots blindly | find O(n) on a chain | trees degenerate |
| 3 | Union by rank **+** path compression (or halving) | amortised O(α(n)) | — |

```python
class DSU:
    def __init__(self, n):
        self.parent, self.rank, self.count = list(range(n)), [0] * n, n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                      # already connected: this edge closes a cycle
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                  # shorter tree under taller
        self.rank[ra] += self.rank[ra] == self.rank[rb]
        self.count -= 1
        return True

def redundant(edges):
    dsu = DSU(len(edges) + 1)
    return next((u, v) for u, v in edges if not dsu.union(u, v))

print(redundant([(1, 2), (1, 3), (2, 3)]), redundant([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]))
```

```text
(2, 3) (1, 4)
```

The first edge that fails to union closes the only cycle; the other cycle edges came earlier, so
it is the *last* cycle edge in input order. Path halving is a one-pass, iterative form of path
compression with the same bound; α (inverse Ackermann) is ≤ 4 for any input that fits in memory.
Either heuristic alone gives O(log n) (amortised). `count` tracks components (islands added
online). Accounts merge: union **emails**. DSU cannot delete edges; process deletions offline.
→ repo: `chapters/ch16_graphs/solutions/ex09_union_find.py`

## 16.10 Dijkstra's algorithm with `heapq`

### Worked problem 4 — cheapest path with non-negative weights (ex10)

*Directed edges (u, v, w), w ≥ 0. Return the cheapest cost from src to dst and one cheapest path.*

| Rung | Idea | Time | Why move up |
|---|---|---|---|
| 0 | BFS (fewest edges) | O(V + E) | **wrong**: 0→1 costs 4, but 0→2→1 costs 3 |
| 1 | Bellman-Ford: relax every edge, V − 1 rounds (16.14) | O(V·E) | ignores w ≥ 0 |
| 2 | Dijkstra, closest unfinished node by linear scan | O(V² + E) | the scan; fine if E ≈ V² |
| 3 | Dijkstra with a binary heap, lazy deletion | O((V + E) log V) | — |

Why it works: the smallest tentative distance cannot improve later; any other route passes a
node at least as far, and non-negative edges never decrease cost.

```python
import heapq, math

def dijkstra(n, edges, src, dst):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist, parent = [math.inf] * n, [-1] * n
    dist[src], heap = 0, [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                          # stale entry: u improved after this push
        if u == dst:
            break                             # dst is final once popped
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v], parent[v] = d + w, u
                heapq.heappush(heap, (d + w, v))
    if dist[dst] == math.inf:
        return math.inf, []
    path = [dst]
    while path[-1] != src:
        path.append(parent[path[-1]])
    return dist[dst], path[::-1]

edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1)]
print(dijkstra(4, edges, 0, 3), dijkstra(4, edges, 3, 0), dijkstra(4, edges, 2, 2))
```

```text
(4, [0, 2, 1, 3]) (inf, []) (0, [2])
```

`heapq` has no decrease-key: push a new pair, skip stale pops. The heap holds up to E entries;
log E ≤ 2 log V without parallel edges. Ties compare the node next, fine for ints; for objects
add a counter (→ §15.2).
**Wrong-but-tempting:** marking visited on push (BFS habit) freezes the first, not the cheapest,
distance; negative edges: for 0→1 (2), 0→2 (5), 2→1 (−4), 1→3 (1) an array Dijkstra that
finalises nodes returns `[0, 2, 5, 3]`, Bellman-Ford `[0, 1, 5, 2]`. **Follow-ups:** network delay
= max distance; minimum-effort path (cost = max edge) uses the same loop; A* adds a heuristic.
→ repo: `chapters/ch16_graphs/solutions/ex10_dijkstra.py`

## 16.11 0-1 BFS ◆

If every weight is 0 or 1, a deque replaces the heap: push a 0-edge neighbour to the **front**
(same distance), a 1-edge neighbour to the **back**. The deque then only ever holds distances d
and d + 1 in order, so it behaves like a priority queue with O(1) operations: O(V + E).
Example: fewest crates ('#') to remove on a walk from top-left to bottom-right.

```python
import math
from collections import deque

def fewest_crates(grid):
    rows, cols = len(grid), len(grid[0])
    dist = [[math.inf] * cols for _ in range(rows)]
    dist[0][0], dq = 0, deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols:
                w = grid[nr][nc] == "#"       # cost of ENTERING the cell
                if dist[r][c] + w < dist[nr][nc]:
                    dist[nr][nc] = dist[r][c] + w
                    (dq.append if w else dq.appendleft)((nr, nc))
    return dist[-1][-1]

print(fewest_crates([".##", "#.#", "##."]), fewest_crates(["...", "##.", "#..", "#.#", "..."]))
```

```text
2 0
```

Plain BFS minimises *moves*: on the snake grid the repo's `plain_bfs_wrong` counts 3 crates on
its fewest-moves route; 0 are needed. Same family: fewest arrow changes (following one is free).
→ repo: `chapters/ch16_graphs/solutions/ex11_zero_one_bfs.py`

## 16.12 Bidirectional BFS ◆

With source and target known, grow a frontier from each end, always expanding the **smaller**,
until they touch. Branching b and distance d: about b^d nodes one-way, 2·b^(d/2) from both ends.
On all 4,096 six-letter words over {a, b, c, d}, `aaaaaa` → `dddddd` expands 3,367 words one-way
and 308 bidirectionally (whole layers, the repo's `count_expanded`).

```python
def ladder_bidirectional(begin, end, words):
    word_set = set(words)
    if end not in word_set:
        return 0
    if begin == end:
        return 1
    alphabet = sorted(set("".join(word_set)))
    front, back, seen, length = {begin}, {end}, {begin, end}, 1
    while front and back:
        if len(front) > len(back):
            front, back = back, front         # always grow the smaller side
        nxt = set()
        for w in front:
            for i in range(len(w)):
                for ch in alphabet:
                    cand = w[:i] + ch + w[i + 1:]
                    if cand in back:
                        return length + 1     # words on the joined path
                    if cand in word_set and cand not in seen:
                        seen.add(cand)
                        nxt.add(cand)
        front, length = nxt, length + 1
    return 0

words = ["hot", "dot", "dog", "lot", "log", "cog"]
print(ladder_bidirectional("hit", "cog", words), ladder_bidirectional("hit", "cog", words[:-1]))
```

```text
5 0
```

Same worst case as BFS; needs reversible edges and a known target.
→ repo: `chapters/ch16_graphs/solutions/ex12_word_ladder_clone_graph.py`

## 16.13 Clone graph, word ladder ◆

**Word ladder** (one letter per step; count words including both ends) is BFS on an implicit
graph. Comparing every pair of words costs O(N²·L); bucket words by wildcard pattern instead
(`h*t` → hot, hit; O(N·L²) to build), or try all 25·L substitutions against a set (16.12). DFS
finds *a* ladder, not the shortest.

**Clone graph**: a dict from original to copy is both the visited set and the way to wire an
edge to an existing copy. Create the copy before exploring, or cycles loop.

```python
from collections import deque

class Node:
    def __init__(self, val, neighbors=None):
        self.val, self.neighbors = val, neighbors or []

def clone_graph(node):
    if node is None:
        return None
    copies = {node: Node(node.val)}
    q = deque([node])
    while q:
        u = q.popleft()
        for v in u.neighbors:
            if v not in copies:
                copies[v] = Node(v.val)       # create first: cycles are safe
                q.append(v)
            copies[u].neighbors.append(copies[v])
    return copies[node]

a, b = Node(1), Node(2)
a.neighbors, b.neighbors = [b], [a]           # 1 <-> 2
c = clone_graph(a)
print(c.val, [n.val for n in c.neighbors], c is a, c.neighbors[0] is b)
```

```text
1 [2] False False
```

O(V + E). The same old → new map copies a linked list with random pointers.
→ repo: `chapters/ch16_graphs/solutions/ex12_word_ladder_clone_graph.py`

## 16.14 Bellman-Ford ○

Relax every edge V − 1 times: after round i, all paths of ≤ i edges are accounted for. O(V·E);
negative weights allowed; if a V-th round still improves something, a negative cycle is reachable.
"Cheapest flight with ≤ k stops" is k + 1 rounds, each reading a **copy** of the previous
round's distances (else one round chains several edges).
→ repo: `chapters/ch16_graphs/solutions/ex10_dijkstra.py`

## 16.15 Floyd-Warshall ○

All pairs: `for k: for i: for j: d[i][j] = min(d[i][j], d[i][k] + d[k][j])`, **k outermost**
(after round k, paths may pass through 0..k). O(V³) time, O(V²) space; negative edges allowed;
a negative `d[i][i]` exposes a negative cycle. For V up to a few hundred.
→ repo: `chapters/ch16_graphs/solutions/ex10_dijkstra.py`

## 16.16 Minimum spanning tree: Kruskal and Prim ○

The cheapest edge set connecting every node of an undirected graph. Cut property: the lightest
edge crossing any cut is in some MST. **Kruskal:** sort edges, keep each that joins two DSU sets
(16.9), O(E log E). **Prim:** grow from one node with a heap of crossing edges, O(E log V). For
0–1 (1), 1–2 (2), 0–2 (3), 2–3 (4) the repo prints
`kruskal: (7, [(0, 1, 1), (1, 2, 2), (2, 3, 4)]) | prim: 7 | brute: 7`.
Fewer than V − 1 edges kept: disconnected.
→ repo: `chapters/ch16_graphs/solutions/ex09_union_find.py`

## 16.17 Practice set

Drill order: ex02 → ex03 → ex04 until the loops are automatic; ex05, ex06; ex07 → ex08; ex09
(DSU from memory); ex10, then ex11, ex12. Tests cross-check each solution against a brute force
or an independent algorithm on seeded random graphs. More: problem bank 079–090 (→ Ch 45).

## Interviewer's view

- **Model first, out loud:** "nodes are cells, edges are 4-neighbours, unweighted → BFS."
- **Complexity in V and E** (or R·C); say where `seen` is marked and why.
- **Iterative** when depth can reach V. **Name preconditions:** BFS equal weights, Dijkstra
  w ≥ 0, topological sort a DAG.
- Red flags: forgetting the outer loop over components, edge direction reversed, `list.pop(0)`,
  a visited-only directed cycle check.

## Exercises

Code: `chapters/ch16_graphs/` (stubs in `exercises/`, run tests with `TARGET=exercises`).

| Id | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Representations and grid neighbours | ★ | build the graph |
| ex02 | Connected components (three rungs) | ★ | DFS + `seen` |
| ex03 | BFS shortest path and layers | ★ | BFS, parent pointers |
| ex04 | Number of islands, labelling, flood fill | ★ | grid DFS/BFS |
| ex05 | Rotting oranges; distance to nearest 0 | ★ | multi-source BFS |
| ex06 | Bipartite check; possible bipartition | ★ | BFS colouring |
| ex07 | Cycle detection, undirected and directed, with the cycle | ★ | three-colour DFS; DSU |
| ex08 | Course schedule (Kahn, DFS, brute) | ★ | topological sort |
| ex09 | Union-Find; redundant edge, provinces, accounts merge; Kruskal and Prim | ★ | DSU; MST |
| ex10 | Dijkstra, network delay, k stops, Bellman-Ford, Floyd-Warshall | ★ | edge relaxation |
| ex11 | Fewest crates to remove; fewest arrow changes | ◆ | 0-1 BFS |
| ex12 | Word ladder (BFS, bidirectional) and clone graph | ◆ | implicit graph; old → new map |

## Checkpoint quiz

1. Why does BFS mark a node when it is enqueued rather than when it is dequeued?
2. Why does a single `visited` set wrongly report a cycle in a directed diamond, and what fixes it?
3. Kahn's algorithm popped 4 of 6 nodes. What do you know about the graph?
4. Why is the heap-popped distance in Dijkstra final, and which input breaks that?
5. A grid's moves cost 0 or 1. Which algorithm, and what is its complexity?

<details>
<summary>Answers</summary>

1. The first discovery is already along a shortest path; marking then keeps each node in the
   queue once (O(V)). Marking on dequeue enqueues a node once per incoming edge.
2. Node 3 is reached by two paths, which is not a cycle. Use three states: an edge into a GRAY
   node (on the current path) is a cycle; BLACK (finished) nodes are safe.
3. It has a cycle: the two leftovers lie on a cycle or behind one, so no order exists; return [].
4. Any other route passes through a node at distance ≥ it and adds non-negative weights. One
   negative edge can make a later route cheaper.
5. 0-1 BFS with a deque (`appendleft` for 0, `append` for 1): O(V + E), O(R·C) on a grid.

</details>

## Summary card

- Adjacency list by default (undirected: both directions); grids stay implicit (`DIRS` + bounds).
- DFS/BFS O(V + E); outer loop over nodes for components; iterative when depth can reach V.
- BFS = fewest edges: `deque`, mark on enqueue, parent dict. Multi-source: seed all at 0.
- Bipartite ⇔ no odd cycle. Directed cycle: edge into GRAY. Undirected: skip parent, or DSU.
- Topological sort: Kahn (`len(order) < n` ⇒ cycle) or reversed DFS finish order.
- DSU: path compression + union by rank, amortised O(α(n)); `union` False ⇒ cycle edge.
- Dijkstra: heap, skip stale pops, w ≥ 0, O((V + E) log V); 0/1 weights → 0-1 BFS.
- Negative weights → Bellman-Ford O(VE); all pairs → Floyd-Warshall O(V³); MST: Kruskal/Prim.
