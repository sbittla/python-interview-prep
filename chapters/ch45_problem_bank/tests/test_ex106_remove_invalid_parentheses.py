import random

import pytest

NAME = "ex106_remove_invalid_parentheses"


def test_examples(load):
    m = load(NAME)
    assert m.solve("()())()") == ["(())()", "()()()"]
    assert m.solve("(a)())()") == ["(a())()", "(a)()()"]
    assert m.solve(")(") == [""]


@pytest.mark.parametrize("s, expected", [
    ("", [""]), ("abc", ["abc"]), ("(((", [""]), ("((x)", ["(x)"]), (")a)b(c(", ["abc"]),
    ("(()(()", ["(())", "()()"]), ("(())", ["(())"]),
])
def test_edge_cases(load, s, expected):
    m = load(NAME)
    assert m.solve(s) == expected
    assert m.minimal(s) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(106)
    for _ in range(300):
        s = "".join(rng.choice("(()x") for _ in range(rng.randint(0, 11)))
        expected = m.brute_force(s)
        assert m.solve(s) == expected
        assert m.bfs(s) == expected
        assert m.minimal(s) == expected
