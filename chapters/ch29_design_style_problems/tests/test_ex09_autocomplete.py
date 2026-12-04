import random

import pytest

SENTENCES = ["i love you", "island", "ironman", "i love coding", "iris", "ice cream"]
COUNTS = [5, 3, 2, 2, 2, 1]


@pytest.fixture
def m(load):
    return load("ex09_autocomplete")


def test_docstring(m):
    ac = m.Autocomplete(["i love you", "island", "ironman", "i love coding"], [5, 3, 2, 2])
    assert ac.suggest("i ") == ["i love you", "i love coding"]
    assert ac.suggest("i") == ["i love you", "island", "i love coding"]


@pytest.mark.parametrize("prefix, want", [
    ("ir", ["iris", "ironman"]),              # tie on count -> alphabetical
    ("x", []), ("island", ["island"]), ("islands", []),
    ("", ["i love you", "island", "i love coding"]),
])
def test_prefixes(m, prefix, want):
    assert m.Autocomplete(SENTENCES, COUNTS).suggest(prefix) == want


def test_duplicate_sentences_in_constructor_are_summed(m):
    ac = m.Autocomplete(["a", "b", "a"], [1, 2, 2])
    assert ac.suggest("") == ["a", "b"]


def test_record_new_and_promote(m):
    ac = m.Autocomplete(SENTENCES, COUNTS)
    for _ in range(3):
        ac.record("iris")
    assert ac.suggest("i") == ["i love you", "iris", "island"]
    ac.record("zebra")
    assert ac.suggest("z") == ["zebra"]


def test_streaming_type(m):
    ac = m.Autocomplete(SENTENCES, COUNTS)
    assert ac.type("i") == ["i love you", "island", "i love coding"]
    assert ac.type(" ") == ["i love you", "i love coding"]
    assert ac.type("a") == []
    assert ac.type("#") == []                         # records "i a"
    assert [ac.type(c) for c in "i "][-1] == ["i love you", "i love coding", "i a"]
    assert ac.type("#") == [] and ac.type("#") == []  # empty submit does not record ""
    assert "" not in ac.counts


def test_k_parameter(m):
    ac = m.Autocomplete(SENTENCES, COUNTS, k=1)
    assert ac.suggest("i") == ["i love you"]
    assert all(len(n.top) <= 1 for n in [ac.root, ac.root.children["i"]])


@pytest.mark.parametrize("seed", range(6))
def test_random_against_brute(m, seed):
    rng = random.Random(seed)
    words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(30)]
    counts = [rng.randint(1, 5) for _ in words]
    k = rng.randint(1, 4)
    ac, brute = m.Autocomplete(words, counts, k), m.AutocompleteBrute(words, counts, k)
    for _ in range(200):
        if rng.random() < 0.3:
            s = rng.choice(words + ["".join(rng.choice("abcd") for _ in range(3))])
            ac.record(s)
            brute.record(s)
        p = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 3)))
        assert ac.suggest(p) == brute.suggest(p) == ac.suggest_dfs(p)
