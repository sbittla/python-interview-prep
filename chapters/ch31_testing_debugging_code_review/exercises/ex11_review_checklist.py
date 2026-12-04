"""
Exercise 11 — A Code-Review Checklist You Can Run            [Tier: ★ Core]
Chapter 31 · Pattern: correctness / complexity / readability / safety + constructive comments
Target time: 35 min

Problem
-------
Turn the review checklist into code so you practise *seeing* each smell.

1. ``review_source(src)`` parses Python source with ``ast`` and returns sorted ``Finding``s
   ``(line, category, rule, message, suggestion)`` for these rules:

   | rule                 | category    | smell                                              |
   |----------------------|-------------|----------------------------------------------------|
   | mutable-default      | correctness | ``def f(x=[])`` / ``{}`` / ``set()``                |
   | swallowed-exception  | correctness | bare ``except:`` or a handler whose body is ``pass``|
   | eval-exec            | safety      | ``eval(...)`` / ``exec(...)``                       |
   | sql-string-building  | safety      | ``.execute(f"...")``, ``%``, ``+`` or ``.format``   |
   | open-without-with    | safety      | ``open(...)`` not used as a ``with`` item           |
   | pop-front-in-loop    | complexity  | ``.pop(0)`` inside a loop (O(n) each)               |
   | list-membership-loop | complexity  | ``x in some_list`` inside a loop                    |
   | compare-none         | readability | ``== None`` / ``!= None``                           |
   | range-len            | readability | ``for i in range(len(xs))``                         |
   | shadow-builtin       | readability | assigning to ``list``, ``dict``, ``id``, ``sum`` ...|

2. ``format_comment(finding)`` writes a constructive review comment: a severity label
   (``blocking`` for correctness/safety, ``should-fix`` for complexity, ``nit`` for
   readability), the line, what and *why*, and a concrete suggestion.
3. ``critique_comment(text)`` checks a human-written comment and returns its problems:
   judgemental or blaming words, no severity label, no suggestion or question.

Examples
--------
>>> [f.rule for f in review_source("def f(x=[]):\\n    return x == None\\n")]
['mutable-default', 'compare-none']
>>> critique_comment("This is obviously wrong, you forgot the empty case.")
['judgemental wording: obviously, wrong, you forgot', 'no severity label', 'no suggestion or question']

Constraints
-----------
- Static only: never import or run the code under review.

Hints
-----
- Subclass ``ast.NodeVisitor``; keep a loop-depth counter and the names bound to lists.
- ``with`` items: remember ``id(item.context_expr)`` so ``open`` inside ``with`` is not flagged.
- A constructive comment has a label, a reason and a suggestion or question.

Follow-ups
----------
- Real tools: ruff/flake8-bugbear (B006 mutable default, B001/E722 bare except), bandit (S307 eval,
  S608 SQL). Know they exist; in the interview you are the linter.
- What does a checklist miss? Wrong requirements, missing tests, naming, API design: the human part.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass

SEVERITY = {"correctness": "blocking", "safety": "blocking", "complexity": "should-fix",
            "readability": "nit"}
BUILTINS = {"list", "dict", "set", "str", "id", "type", "sum", "max", "min", "len", "input",
            "filter", "map", "object", "hash", "iter", "next", "format"}


@dataclass(frozen=True, order=True)
class Finding:
    line: int
    category: str
    rule: str
    message: str
    suggestion: str


def review_source(src: str) -> list[Finding]:
    raise NotImplementedError("TODO")


def solve(src: str) -> list[str]:
    return [f"{f.line}:{f.rule}" for f in review_source(src)]


def format_comment(f: Finding) -> str:
    raise NotImplementedError("TODO")


def critique_comment(text: str) -> list[str]:
    raise NotImplementedError("TODO")


SNIPPET = '''\
def load_users(path, cache={}):
    f = open(path)
    seen = []
    for line in f:
        name, age = line.split(",")
        if name in seen:
            continue
        seen.append(name)
        cache[name] = eval(age)
    return cache

def oldest(db, city):
    rows = db.execute(f"SELECT name, age FROM users WHERE city = '{city}'").fetchall()
    queue = list(rows)
    best = None
    while queue:
        row = queue.pop(0)
        if best == None or row[1] > best[1]:
            best = row
    try:
        return best[0]
    except:
        return None
'''


def main() -> None:
    findings = review_source(SNIPPET)
    print(f"{len(findings)} findings in SNIPPET:")
    for f in findings:
        print("  " + format_comment(f))
    by_cat: dict[str, int] = {}
    for f in findings:
        by_cat[f.category] = by_cat.get(f.category, 0) + 1
    print("by category:", dict(sorted(by_cat.items())))
    print("strings and comments are not code:",
          review_source("msg = 'x == None'  # eval(x)\n"))
    print()
    for text in ["This is obviously wrong, you forgot the empty case.",
                 "[blocking] line 6: `in seen` is O(n), so the loop is O(n^2) on big files. "
                 "Could seen be a set?"]:
        print(f"{text!r}\n  -> {critique_comment(text) or 'constructive'}")


if __name__ == "__main__":
    main()
