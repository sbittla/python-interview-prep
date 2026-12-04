import random

import pytest

NAME = "ex112_interleaving_strings"


def test_examples(load):
    m = load(NAME)
    assert m.solve("aabcc", "dbbca", "aadbbcbcac") is True
    assert m.solve("aabcc", "dbbca", "aadbbbaccc") is False
    assert m.solve("", "", "") is True


@pytest.mark.parametrize("a, b, c, expected", [
    ("", "abc", "abc", True), ("abc", "", "abd", False), ("a", "b", "abx", False), ("ab", "ac", "acab", True),
    ("abc", "abc", "aabbcc", True), ("a" * 100, "a" * 99 + "b", "b" + "a" * 199, False),
])
def test_edge_cases(load, a, b, c, expected):
    m = load(NAME)
    assert m.solve(a, b, c) is expected
    assert m.minimal(a, b, c) is expected


def test_random_matches_all_rungs(load):
    m = load(NAME)
    rng = random.Random(112)
    for _ in range(300):
        a = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
        b = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
        if rng.random() < 0.5:  # build a genuine interleaving, maybe perturbed
            chars, i, j = [], 0, 0
            while i < len(a) or j < len(b):
                if j == len(b) or (i < len(a) and rng.random() < 0.5):
                    chars.append(a[i]); i += 1
                else:
                    chars.append(b[j]); j += 1
            c = "".join(chars)
        else:
            c = "".join(rng.choice("ab") for _ in range(len(a) + len(b) + rng.choice([0, 0, 1])))
        expected = m.brute_force(a, b, c)
        assert m.memoised(a, b, c) == expected
        assert m.tabulated(a, b, c) == expected
        assert m.solve(a, b, c) == expected
        assert m.minimal(a, b, c) == expected
