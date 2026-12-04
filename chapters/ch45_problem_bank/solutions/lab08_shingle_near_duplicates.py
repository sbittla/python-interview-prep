"""
AI Lab 08 — Near-Duplicate Chunks by Shingle Jaccard        [Tier: ★ Core]
Chapter 45 · AI lab · Beginner · Theme: retrieval · Target time: 20 min

Problem
-------
Scraped knowledge bases are full of near-copies (the same FAQ with a different footer).
Indexing them wastes space and fills the top-k with clones. Write
`solve(docs, k=3, threshold=0.5)` returning every pair (i, j), i < j, whose word
**k-shingle** sets have Jaccard similarity >= `threshold`, sorted.

- `shingles(text, k)`: the set of tuples of k consecutive lowercase words
  (`text.lower().split()`). A text with 1..k-1 words has one shingle: all its words.
  An empty text has no shingles.
- `jaccard(a, b) = |a & b| / |a | b|`, defined as 1.0 when both sets are empty.

Use an inverted index from shingle to documents so only documents that share a shingle
are compared (plus the special cases below).

Examples
--------
>>> docs = ["the cat sat on the mat", "the cat sat on a mat", "dogs bark loudly"]
>>> solve(docs, k=2, threshold=0.4)
[(0, 1)]
>>> round(jaccard(shingles(docs[0], 2), shingles(docs[1], 2)), 3)
0.429

Constraints
-----------
- Up to 10^4 documents of up to 10^3 words; 0 <= threshold <= 1; k >= 1.

Hidden edge cases
-----------------
- Two empty documents have Jaccard 1.0 but share no shingle, so the index never pairs them.
- threshold == 0 means *every* pair qualifies, including pairs that share nothing.
- Duplicate shingles inside one doc count once (they are sets).
- Short docs (fewer than k words) still get a single shingle and can match.

Hints
-----
1. Build shingle -> [doc ids]; every list of length m yields m(m-1)/2 candidate pairs and
   you can count shared shingles per pair while you go.
2. Then J = shared / (|A| + |B| - shared).

Approach ladder
---------------
1. Brute force — Jaccard for all N(N-1)/2 pairs. O(N^2 * S) time (S shingles per doc).
2. Optimal (for sparse overlap) — inverted index; count shared shingles only for pairs that
   co-occur. O(sum over shingles of m^2) time, which is near-linear when duplicates are
   rare. We move up because most pairs share nothing. (Lab 11 removes the remaining
   worst case with MinHash LSH.)

Complexity
----------
Optimal: O(N * S + P) time where P is the number of co-occurring (pair, shingle) hits;
O(N * S + pairs) space.

Follow-ups
----------
- Character shingles for short texts; hashing shingles to 64-bit ints to save memory.
- Keep one representative per cluster (union-find over the reported pairs).
- MinHash + LSH for millions of documents (lab 11).

Common wrong answers
--------------------
- Dropping documents shorter than k words entirely.
- Using the index for threshold 0 and missing all non-overlapping pairs.
- Dividing by `len(a) + len(b)` instead of the union size.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import combinations


def shingles(text: str, k: int) -> set[tuple[str, ...]]:
    words = text.lower().split()
    if not words:
        return set()
    if len(words) < k:
        return {tuple(words)}
    return {tuple(words[i:i + k]) for i in range(len(words) - k + 1)}


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def brute_force(docs: list[str], k: int = 3, threshold: float = 0.5) -> list[tuple[int, int]]:
    """Compare all pairs (O(N^2 * S))."""
    sets = [shingles(d, k) for d in docs]
    return [(i, j) for i, j in combinations(range(len(docs)), 2) if jaccard(sets[i], sets[j]) >= threshold]


def solve(docs: list[str], k: int = 3, threshold: float = 0.5) -> list[tuple[int, int]]:
    """Inverted index over shingles; count shared shingles per co-occurring pair."""
    n = len(docs)
    if threshold <= 0:
        return list(combinations(range(n), 2))
    sets = [shingles(d, k) for d in docs]
    postings: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for i, s in enumerate(sets):
        for sh in s:
            postings[sh].append(i)
    shared: dict[tuple[int, int], int] = defaultdict(int)
    for ids in postings.values():
        for pair in combinations(ids, 2):
            shared[pair] += 1
    out = [(i, j) for (i, j), c in shared.items() if c / (len(sets[i]) + len(sets[j]) - c) >= threshold]
    empties = [i for i, s in enumerate(sets) if not s]
    out.extend(combinations(empties, 2))  # J(empty, empty) = 1.0, never co-occur in the index
    return sorted(out)


# Minimal interview version
def minimal(docs, k=3, threshold=0.5):
    S = [shingles(d, k) for d in docs]
    return [(i, j) for i in range(len(S)) for j in range(i + 1, len(S))
            if (len(S[i] & S[j]) / len(S[i] | S[j]) if S[i] or S[j] else 1.0) >= threshold]


def main() -> None:
    docs = ["the cat sat on the mat", "the cat sat on a mat", "dogs bark loudly",
            "The cat sat on the mat", "", "", "dogs bark"]
    print(f"k=2, t=0.4: {solve(docs, 2, 0.4)}")
    print(f"k=3, t=0.9: {solve(docs, 3, 0.9)}")
    print(f"k=2, t=0.0: {len(solve(docs, 2, 0.0))} pairs (all {len(docs) * (len(docs) - 1) // 2})")
    print(f"short docs, k=5: {solve(['dogs bark', 'Dogs  bark', 'cats'], 5, 1.0)}")
    print(f"J(doc0, doc1) for k=2: {jaccard(shingles(docs[0], 2), shingles(docs[1], 2)):.3f}")
    agree = all(solve(docs, k, t) == brute_force(docs, k, t) == minimal(docs, k, t)
                for k in (1, 2, 3) for t in (0.0, 0.3, 0.6, 1.0))
    print(f"brute force and minimal agree: {agree}")


if __name__ == "__main__":
    main()
