import random

import pytest

NAME = "ex014_text_justification"


def test_examples(load):
    m = load(NAME)
    assert m.solve(["This", "is", "an", "example", "of", "text", "justification."], 16) == [
        "This    is    an", "example  of text", "justification.  "]
    assert m.solve(["What", "must", "be", "acknowledgment", "shall", "be"], 16) == [
        "What   must   be", "acknowledgment  ", "shall be        "]


@pytest.mark.parametrize("words, width, expected", [
    (["exactly"], 7, ["exactly"]),
    (["a"], 4, ["a   "]),
    (["a", "b", "c", "d", "e"], 3, ["a b", "c d", "e  "]),
    (["aaaa", "b", "cc"], 4, ["aaaa", "b cc"]),
    (["ab", "c", "d", "efgh"], 7, ["ab  c d", "efgh   "]),
    (["long", "x"], 4, ["long", "x   "]),
])
def test_edge_cases(load, words, width, expected):
    m = load(NAME)
    assert m.solve(words, width) == expected
    assert m.minimal(words, width) == expected


def test_random_matches_round_robin(load):
    m = load(NAME)
    rng = random.Random(14)
    for _ in range(400):
        width = rng.randint(1, 15)
        words = ["x" * rng.randint(1, width) for _ in range(rng.randint(1, 12))]
        expected = m.round_robin(words, width)
        assert all(len(line) == width for line in expected)
        assert " ".join(" ".join(expected).split()) == " ".join(words)
        assert m.solve(words, width) == expected
        assert m.minimal(words, width) == expected
