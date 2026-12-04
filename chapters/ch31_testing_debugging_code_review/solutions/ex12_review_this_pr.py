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

Approach ladder
---------------
1. Brute force — read top to bottom and comment on whatever you notice first (usually names).
   You spend the time box on nits and miss the blocking bug.
2. Improved   — run it on a tiny input you can total by hand: the wrong output points at the
   correctness bugs fast. O(rows) to run.
3. Optimal    — run it, then sweep the checklist in priority order: correctness, safety,
   complexity, readability. Label severity so the author fixes blockers first; end with
   one thing done well. Why move up: severity order is what reviewers are graded on.
   The fix is O(rows) time plus O(c log c) to sort; ``heapq.nlargest`` makes it O(c log n).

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


REVIEW = [
    Comment(13, "blocking", "correctness",
            "`d[c] = amount` overwrites the previous total, so each customer keeps only their "
            "last order. Suggestion: `d[c] = d.get(c, 0) + amount` (or a Counter)."),
    Comment(14, "blocking", "correctness",
            "The sort is ascending, so this returns the smallest spenders. Suggestion: sort by "
            "(-total, name) so ties are deterministic, or use heapq.nlargest."),
    Comment(9, "blocking", "correctness",
            "The bare `except: pass` does not skip the bad row: the loop goes on with `amount` "
            "still a string, so the header and 'dev,not-a-number' are stored as text and the "
            "sort crashes with TypeError. Suggestion: catch ValueError, record the row number "
            "and `continue`; skip the header explicitly."),
    Comment(2, "should-fix", "safety",
            "The file is not closed by a `with`, and `readlines()` loads it all into memory. Suggestion: "
            "`with open(path, newline='') as f:` and iterate with csv.reader."),
    Comment(11, "should-fix", "complexity",
            "`c not in l` is a list scan, O(customers) per row. Could the dict keys be the only "
            "customer collection? Then `l` disappears."),
    Comment(3, "nit", "readability",
            "`l` and `d` are hard to read (`l` looks like 1). Suggestion: `customers`, `totals`."),
    Comment(8, "question", "correctness",
            "Amounts are money: are float totals acceptable, or should we sum Decimal or "
            "integer cents so 0.1 + 0.2 cannot drift?"),
]

PLANTED = {
    "overwrite-not-accumulate": (13, "correctness"),
    "ascending-sort": (14, "correctness"),
    "swallowed-errors-reuse-row": (9, "correctness"),
    "file-not-closed": (2, "safety"),
    "list-membership": (11, "complexity"),
}


def score_review(review: list[Comment]) -> tuple[list[str], list[str]]:
    found = [d for d, (line, cat) in PLANTED.items()
             if any(c.line == line and c.category == cat for c in review)]
    return found, [d for d in PLANTED if d not in found]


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
    if n < 0:
        raise ValueError("n must be >= 0")
    totals: dict[str, float] = {}
    skipped: list[int] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)                                  # header
        for row_no, row in enumerate(reader, start=1):
            try:
                customer, amount = row[0].strip(), float(row[1])
            except (ValueError, IndexError):
                skipped.append(row_no)
                continue
            totals[customer] = totals.get(customer, 0.0) + amount
    top = heapq.nsmallest(n, totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return top, skipped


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
