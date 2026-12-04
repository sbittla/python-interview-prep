import random
import re

import pytest

NAME = "ex115_regex_dot_star"


def test_examples(load):
    m = load(NAME)
    assert m.solve("aa", "a") is False
    assert m.solve("aa", "a*") is True
    assert m.solve("mississippi", "mis*is*p*.") is False


@pytest.mark.parametrize("text, pattern, expected", [
    ("", "a*b*c*", True), ("", "", True), ("a", "", False), ("", "a", False), ("a", "a*a", True),
    ("ab", ".*", True), ("", ".*", True), ("aab", "c*a*b", True), ("abc", "a.c", True), ("ab", ".*c", False),
])
def test_edge_cases(load, text, pattern, expected):
    m = load(NAME)
    assert m.solve(text, pattern) is expected
    assert m.minimal(text, pattern) is expected


def test_adversarial_is_fast(load):
    m = load(NAME)
    assert m.solve("a" * 30, "a*" * 14 + "b") is False
    assert m.solve("a" * 30, "a*" * 14 + "a") is True


def test_random_matches_re_and_brute_force(load):
    m = load(NAME)
    rng = random.Random(115)
    for _ in range(500):
        text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 6)))
        pattern = "".join(rng.choice("ab.") + ("*" if rng.random() < 0.4 else "") for _ in range(rng.randint(0, 5)))
        expected = re.fullmatch(pattern, text) is not None
        assert m.brute_force(text, pattern) == expected
        assert m.memoised(text, pattern) == expected
        assert m.tabulated(text, pattern) == expected
        assert m.solve(text, pattern) == expected
        assert m.minimal(text, pattern) == expected
