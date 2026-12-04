"""
AI Lab 07 — Inverted Index with AND Queries                 [Tier: ★ Core]
Chapter 45 · AI lab · Beginner · Theme: retrieval · Target time: 15 min

Problem
-------
Before any embedding model runs, many RAG systems pre-filter with keywords ("must mention
both 'refund' and 'invoice'"). Implement:

- `build_index(docs)`: map every term to the **sorted list of distinct doc ids** that
  contain it. Terms are lowercase runs of letters/digits (`re.findall(r"[a-z0-9]+", ...)`
  on the lowercased text); the doc id is the position in `docs`.
- `solve(index, query)`: the sorted doc ids that contain **every** query term.

Intersect the posting lists, starting from the shortest one, with a two-pointer merge.
An empty query (no terms) returns [] by definition.

See also: Chapter 40 ex02 (BM25 scoring over an inverted index).

Examples
--------
>>> idx = build_index(["Refund the invoice", "invoice paid", "refund denied; invoice void"])
>>> solve(idx, "invoice REFUND")
[0, 2]
>>> solve(idx, "invoice")
[0, 1, 2]
>>> solve(idx, "refund unicorn")
[]

Constraints
-----------
- Up to 10^5 documents; posting lists can hold 10^5 ids.
- The answer must be exact and sorted.

Hidden edge cases
-----------------
- A term repeated inside one document appears once in its posting list.
- A query term repeated ("invoice invoice") behaves like the single term.
- An unknown query term makes the answer [] immediately.
- Query with only punctuation -> no terms -> [].

Hints
-----
1. Building: iterate docs in order and append the doc id to each *distinct* term's list;
   the lists come out sorted for free.
2. Intersecting: sort the posting lists by length; the result can never be longer than
   the shortest list, so start there and stop as soon as it is empty.

Approach ladder
---------------
1. Brute force — scan every document and check all terms. O(N * D) time for N documents
   of length D; ignores the index entirely.
2. Set intersection — `set.intersection(*postings)`, then sort. O(sum of list lengths)
   expected time plus O(R log R) for the sort; allocates sets.
3. Optimal — two-pointer merge of sorted lists, shortest first, with early exit.
   O(sum of list lengths) time, no hashing, output already sorted. We move up because
   real engines keep postings sorted on disk and stream them.

Complexity
----------
Build: O(total terms). Query: O(sum of posting-list lengths) time, O(result) space.

Follow-ups
----------
- Galloping (exponential) search when one list is far shorter than the other.
- OR and NOT queries; phrase queries with stored positions.
- Compress postings with delta + variable-byte encoding.

Common wrong answers
--------------------
- Appending the doc id once per occurrence, which duplicates ids in the postings.
- Returning all docs for an empty query without saying so.
- Forgetting to lowercase the query the same way as the documents.
"""
from __future__ import annotations

import re


def _terms(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def build_index(docs: list[str]) -> dict[str, list[int]]:
    index: dict[str, list[int]] = {}
    for doc_id, text in enumerate(docs):
        for term in set(_terms(text)):
            index.setdefault(term, []).append(doc_id)
    return index


def brute_force(docs: list[str], query: str) -> list[int]:
    """Scan every document (no index)."""
    q = set(_terms(query))
    if not q:
        return []
    return [i for i, text in enumerate(docs) if q <= set(_terms(text))]


def _intersect(a: list[int], b: list[int]) -> list[int]:
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return out


def solve(index: dict[str, list[int]], query: str) -> list[int]:
    """Two-pointer intersection of sorted postings, shortest list first."""
    terms = set(_terms(query))
    if not terms:
        return []
    postings = []
    for t in terms:
        if t not in index:
            return []
        postings.append(index[t])
    postings.sort(key=len)
    result = postings[0]
    for p in postings[1:]:
        result = _intersect(result, p)
        if not result:
            break
    return list(result)


# Minimal interview version
def minimal(index, query):
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    if not terms:
        return []
    return sorted(set.intersection(*(set(index.get(t, ())) for t in terms)))


def main() -> None:
    docs = ["Refund the invoice", "invoice paid", "refund denied; invoice void",
            "Invoice, invoice, INVOICE!", "nothing here"]
    idx = build_index(docs)
    print(f"postings for 'invoice': {idx['invoice']}")
    for q in ("invoice REFUND", "invoice", "refund unicorn", "invoice invoice", "?!", ""):
        print(f"query {q!r:18} -> {solve(idx, q)}")
    print(f"brute force agrees: {all(brute_force(docs, q) == solve(idx, q) for q in ('invoice refund', 'paid', 'void x'))}")
    print(f"minimal agrees: {minimal(idx, 'invoice refund') == solve(idx, 'invoice refund')}")


if __name__ == "__main__":
    main()
