import random

import pytest

NAME = "ex086_alien_alphabet"


def test_examples(load):
    m = load(NAME)
    assert m.solve(["wrt", "wrf", "er", "ett", "rftt"]) == "wertf"
    assert m.solve(["z", "x", "z"]) == ""
    assert m.solve(["abc", "ab"]) == ""
    assert m.solve(["ba", "bc"]) == "abc"


@pytest.mark.parametrize(
    "words, expected",
    [
        (["z"], "z"),
        (["z", "z"], "z"),
        (["ab", "abc"], "abc"),
        (["qa", "qb", "pa"], "abqp"),
        (["cab", "cba", "a"], "cab"),
        (["ab", "ab", "ac", "ac"], "abc"),
    ],
)
def test_edge_cases(load, words, expected):
    m = load(NAME)
    assert m.solve(words) == expected
    assert m.minimal(words) == expected


def test_fifo_is_valid_but_maybe_not_smallest(load):
    m = load(NAME)
    words = ["ca", "cb", "d"]
    fifo = m.kahn_fifo(words)
    assert sorted(fifo) == list("abcd") and fifo != m.solve(words) == "abcd"


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(86)
    for _ in range(300):
        k = rng.randint(1, 5)
        alphabet = rng.sample("abcdefg", k)
        rank = {ch: i for i, ch in enumerate(alphabet)}
        words = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 6))]
        if rng.random() < 0.8:
            words.sort(key=lambda w: [rank[c] for c in w])
        expected = m.brute_force(words)
        assert m.solve(words) == expected
        assert m.minimal(words) == expected
