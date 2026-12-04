import pytest

M = "ex11_review_checklist"


def rules(m, src):
    return [(f.line, f.rule) for f in m.review_source(src)]


@pytest.mark.parametrize("src, expected", [
    ("def f(x=[]): pass\n", [(1, "mutable-default")]),
    ("def f(*, x=dict()): pass\n", [(1, "mutable-default")]),
    ("def f(x=None, y=()): pass\n", []),
    ("try:\n    1\nexcept:\n    2\n", [(3, "swallowed-exception")]),
    ("try:\n    1\nexcept ValueError:\n    pass\n", [(3, "swallowed-exception")]),
    ("try:\n    1\nexcept ValueError:\n    raise\n", []),
    ("x = eval(s)\n", [(1, "eval-exec")]),
    ("cur.execute(f'SELECT * FROM t WHERE id={i}')\n", [(1, "sql-string-building")]),
    ("cur.execute('SELECT ' + col)\n", [(1, "sql-string-building")]),
    ("cur.execute('SELECT * FROM t WHERE id=?', (i,))\n", []),
    ("f = open(p)\n", [(1, "open-without-with")]),
    ("with open(p) as f:\n    pass\n", []),
    ("while q:\n    q.pop(0)\n", [(2, "pop-front-in-loop")]),
    ("q.pop(0)\n", []),
    ("seen = []\nfor x in xs:\n    if x in seen:\n        pass\n", [(3, "list-membership-loop")]),
    ("seen = set()\nfor x in xs:\n    if x in seen:\n        pass\n", []),
    ("if x == None:\n    pass\n", [(1, "compare-none")]),
    ("if x is None:\n    pass\n", []),
    ("for i in range(len(xs)):\n    pass\n", [(1, "range-len")]),
    ("list = [1]\n", [(1, "shadow-builtin")]),
    ("def f(id): pass\n", [(1, "shadow-builtin")]),
    ("s = 'x == None; eval(y)'  # open(z)\n", []),
])
def test_rules(load, src, expected):
    assert rules(load(M), src) == expected


def test_snippet_covers_every_category(load):
    m = load(M)
    findings = m.review_source(m.SNIPPET)
    assert {f.category for f in findings} == {"correctness", "safety", "complexity", "readability"}
    assert len(findings) == 8
    assert m.solve(m.SNIPPET)[0] == "1:mutable-default"


def test_format_comment_has_label_reason_and_suggestion(load):
    m = load(M)
    for f in m.review_source(m.SNIPPET):
        text = m.format_comment(f)
        assert text.startswith(f"[{m.SEVERITY[f.category]}] line {f.line}")
        assert "Suggestion:" in text
        assert m.critique_comment(text) == []


@pytest.mark.parametrize("text, problems", [
    ("This is obviously wrong, you forgot the empty case.",
     ["judgemental wording: obviously, wrong, you forgot", "no severity label",
      "no suggestion or question"]),
    ("[nit] Could this be named `totals`?", []),
    ("[blocking] Just add a lock.", ["judgemental wording: just", "no suggestion or question"]),
    ("question: what happens when the list is empty?", []),
])
def test_critique_comment(load, text, problems):
    assert load(M).critique_comment(text) == problems
