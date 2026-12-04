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

Approach ladder
---------------
1. Brute force — regex over lines: ``"== None"`` also matches inside strings and comments;
   cannot tell whether ``open`` is inside ``with``. O(n) but noisy.
2. Improved   — ``ast.walk`` with one check per node type: no false hits in strings, O(n) nodes.
3. Optimal    — a ``NodeVisitor`` that tracks context (loop depth, names bound to lists,
   ``with`` items) so complexity rules fire only inside loops. Still one O(n) pass.
   Why move up: context is what separates a real finding from noise.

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


class Reviewer(ast.NodeVisitor):
    def __init__(self) -> None:
        self.findings: list[Finding] = []
        self.loop_depth = 0
        self.list_names: set[str] = set()
        self.with_items: set[int] = set()

    def add(self, node: ast.AST, category: str, rule: str, message: str, suggestion: str) -> None:
        self.findings.append(Finding(node.lineno, category, rule, message, suggestion))

    # -- functions: defaults and shadowed parameter names
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        for default in node.args.defaults + [d for d in node.args.kw_defaults if d]:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)) or (
                    isinstance(default, ast.Call) and isinstance(default.func, ast.Name)
                    and default.func.id in {"list", "dict", "set"}):
                self.add(default, "correctness", "mutable-default",
                         "the default is created once and shared by every call",
                         "default to None and create the object inside the function")
        for arg in node.args.args + node.args.kwonlyargs:
            if arg.arg in BUILTINS:
                self.add(arg, "readability", "shadow-builtin",
                         f"parameter {arg.arg!r} hides the builtin", "rename it")
        saved, self.list_names = self.list_names, set()
        self.generic_visit(node)
        self.list_names = saved

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Name):
                if target.id in BUILTINS:
                    self.add(target, "readability", "shadow-builtin",
                             f"{target.id!r} hides the builtin", "pick a descriptive name")
                is_list = isinstance(node.value, (ast.List, ast.ListComp)) or (
                    isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
                    and node.value.func.id == "list")
                (self.list_names.add if is_list else self.list_names.discard)(target.id)
        self.generic_visit(node)

    # -- loops give context to the complexity rules
    def _loop(self, node: ast.AST) -> None:
        self.loop_depth += 1
        self.generic_visit(node)
        self.loop_depth -= 1

    def visit_For(self, node: ast.For) -> None:
        it = node.iter
        if (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range"
                and len(it.args) == 1 and isinstance(it.args[0], ast.Call)
                and isinstance(it.args[0].func, ast.Name) and it.args[0].func.id == "len"):
            self.add(node, "readability", "range-len", "index loop over a sequence",
                     "iterate directly, or use enumerate() when you need the index")
        self.visit(node.iter)                        # the iterable is evaluated once
        self.loop_depth += 1
        for child in node.body + node.orelse:
            self.visit(child)
        self.loop_depth -= 1

    visit_While = _loop

    def visit_With(self, node: ast.With) -> None:
        self.with_items.update(id(item.context_expr) for item in node.items)
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.add(node, "correctness", "swallowed-exception",
                     "bare except also catches KeyboardInterrupt and hides bugs",
                     "catch the specific exception you expect")
        elif all(isinstance(stmt, ast.Pass) for stmt in node.body):
            self.add(node, "correctness", "swallowed-exception",
                     "the error is silently discarded", "log it, handle it, or let it propagate")
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Eq, ast.NotEq)) and (
                    isinstance(right, ast.Constant) and right.value is None):
                self.add(node, "readability", "compare-none", "== None can be fooled by __eq__",
                         "use 'is None' / 'is not None'")
            if (isinstance(op, (ast.In, ast.NotIn)) and self.loop_depth
                    and isinstance(right, ast.Name) and right.id in self.list_names):
                self.add(node, "complexity", "list-membership-loop",
                         f"'in {right.id}' scans a list: O(n) per check inside a loop",
                         f"make {right.id} a set (O(1) average membership)")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func
        if isinstance(func, ast.Name) and func.id in {"eval", "exec"}:
            self.add(node, "safety", "eval-exec", f"{func.id}() runs arbitrary code",
                     "parse the data instead (int(), float(), json.loads, ast.literal_eval)")
        if isinstance(func, ast.Name) and func.id == "open" and id(node) not in self.with_items:
            self.add(node, "safety", "open-without-with",
                     "the file is not closed if an exception occurs",
                     "use 'with open(...) as f:'")
        if isinstance(func, ast.Attribute):
            if func.attr == "execute" and node.args and _is_built_string(node.args[0]):
                self.add(node, "safety", "sql-string-building",
                         "SQL built from strings allows injection",
                         "use placeholders: execute('... WHERE id = ?', (value,))")
            if (func.attr == "pop" and self.loop_depth and len(node.args) == 1
                    and isinstance(node.args[0], ast.Constant) and node.args[0].value == 0):
                self.add(node, "complexity", "pop-front-in-loop",
                         "list.pop(0) shifts every element: O(n) per call",
                         "use collections.deque and popleft()")
        self.generic_visit(node)


def _is_built_string(node: ast.AST) -> bool:
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mod, ast.Add)):
        return True
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "format")


def review_source(src: str) -> list[Finding]:
    reviewer = Reviewer()
    reviewer.visit(ast.parse(src))
    return sorted(set(reviewer.findings))


def solve(src: str) -> list[str]:
    return [f"{f.line}:{f.rule}" for f in review_source(src)]


def format_comment(f: Finding) -> str:
    return (f"[{SEVERITY[f.category]}] line {f.line} ({f.category}): {f.message}. "
            f"Suggestion: {f.suggestion}.")


_JUDGEMENT = re.compile(r"\b(obviously|clearly|simply|just|lazy|stupid|terrible|sloppy|"
                        r"you forgot|you didn't|why would you|wrong)\b", re.I)
_LABEL = re.compile(r"^\s*\[?(blocking|should-fix|nit|question|praise)\b", re.I)
_ACTION = re.compile(r"\b(suggest(ion)?|consider|could|how about|what if|instead|use)\b|\?", re.I)


def critique_comment(text: str) -> list[str]:
    problems = []
    words = [m.group(0).lower() for m in _JUDGEMENT.finditer(text)]
    if words:
        problems.append("judgemental wording: " + ", ".join(dict.fromkeys(words)))
    if not _LABEL.search(text):
        problems.append("no severity label")
    if not _ACTION.search(text):
        problems.append("no suggestion or question")
    return problems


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
