"""
Exercise 12 — "Review This PR" Timed Exercise                 [Tier: ★ Core]
Chapter 31 · Pattern: read, run, comment by severity, propose a fix · Target time: 20 min

Problem
-------
A pull request adds ``top_spenders(path, n)``: read a CSV of ``customer,amount`` rows and
return the ``n`` customers with the largest total spend, biggest first. The code is in
``PR_CODE`` (line numbers below refer to it). In 20 minutes:

1. Find the defects. Write each as a ``Comment(line, severity, category, text)`` in ``REVIEW``:
   severity ``blocking`` / ``should-fix`` / ``nit`` / ``question``; category ``correctness``,
   ``complexity``, ``readability`` or ``safety``; text says what, why, and what to do instead.
2. ``score_review(review)`` checks your comments against the planted-defect key ``PLANTED``
   (a comment matches a defect when its line and category both agree) and returns
   ``(found, missed)`` defect ids.
3. Write the corrected ``top_spenders(path, n) -> (top, skipped)``: ``top`` is a list of
   ``(customer, total)`` sorted by total descending then name; ``skipped`` lists the 1-based
   data-row numbers that could not be parsed (reported, not silently dropped).

Examples
--------
>>> top_spenders(DATA, 3)
([('cho', 55.0), ('ben', 52.5), ('ana', 50.0)], [5])

Constraints
-----------
- Files up to 10^7 rows: one streaming pass; O(c) memory for c customers.

Hints
-----
- Run the PR first on the real file and on a tiny clean file you can total by hand.
- Then sweep: correctness, safety, complexity, readability. Label each comment's severity.
- The fix: ``csv.reader``, skip the header, ``continue`` on bad rows, accumulate, sort desc.

Follow-ups
----------
- Money as float: totals like 0.1 + 0.2 drift; use ``Decimal`` or integer cents (§7.8).
- The CSV has a header; what if columns are reordered? (``csv.DictReader``.)
- Ties: the PR does not say. Ask, then pin the answer in a test.
"""
from __future__ import annotations

import csv
import heapq
import tempfile
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "ex12_orders.csv"

PR_CODE = '''\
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
'''


@dataclass(frozen=True)
class Comment:
    line: int
    severity: str
    category: str
    text: str


REVIEW = []  # TODO: fill in

PLANTED = {
    "overwrite-not-accumulate": (13, "correctness"),
    "ascending-sort": (14, "correctness"),
    "swallowed-errors-reuse-row": (9, "correctness"),
    "file-not-closed": (2, "safety"),
    "list-membership": (11, "complexity"),
}


def score_review(review: list[Comment]) -> tuple[list[str], list[str]]:
    raise NotImplementedError("TODO")


def run_pr(path: Path, n: int) -> tuple[object, int]:
    """Run the PR's code; return (result or "Type: message", files it left open)."""
    opened = []

    def tracking_open(*args, **kwargs):
        f = open(*args, **kwargs)
        opened.append(f)
        return f

    namespace: dict = {"open": tracking_open}
    exec(compile(PR_CODE, "<pr>", "exec"), namespace)  # noqa: S102 - our own constant string
    try:
        outcome: object = namespace["top_spenders"](path, n)
    except Exception as exc:  # noqa: BLE001 - we report what the PR does
        outcome = f"{type(exc).__name__}: {exc}"
    leaked = sum(not f.closed for f in opened)
    for f in opened:
        f.close()
    return outcome, leaked


def top_spenders(path: Path, n: int) -> tuple[list[tuple[str, float]], list[int]]:
    raise NotImplementedError("TODO")


def solve(path: Path, n: int) -> list[tuple[str, float]]:
    return top_spenders(path, n)[0]


def main() -> None:
    outcome, leaked = run_pr(DATA, 3)
    print("PR on the real file:", outcome, f"(files left open: {leaked})")
    with tempfile.TemporaryDirectory() as tmp:      # remove header and bad row: other bugs show
        clean = Path(tmp) / "clean.csv"
        rows = [r for r in DATA.read_text(encoding="utf-8").splitlines()[1:] if "dev" not in r]
        clean.write_text("\n".join(rows) + "\n", encoding="utf-8")
        print("PR on clean rows:   ", run_pr(clean, 3)[0])
    print("fixed, real file:   ", top_spenders(DATA, 3))
    print()
    for c in sorted(REVIEW, key=lambda c: ["blocking", "should-fix", "question", "nit"]
                    .index(c.severity)):
        print(f"[{c.severity}] line {c.line} ({c.category}): {c.text}")
    found, missed = score_review(REVIEW)
    print(f"\nplanted defects found: {len(found)}/{len(PLANTED)}; missed: {missed}")
    print("a nits-only review finds:",
          score_review([c for c in REVIEW if c.severity == "nit"])[0])


if __name__ == "__main__":
    main()
