import random

import pytest

WORDS = ["hot", "dot", "dog", "lot", "log", "cog"]


def test_examples(load):
    m = load("ex12_word_ladder_clone_graph")
    assert m.solve("hit", "cog", WORDS) == 5
    assert m.solve("hit", "cog", WORDS[:-1]) == 0
    assert m.ladder_bidirectional("hit", "cog", WORDS) == 5
    path = m.ladder_path("hit", "cog", WORDS)
    assert path[0] == "hit" and path[-1] == "cog" and len(path) == 5
    assert all(m._adjacent(a, b) for a, b in zip(path, path[1:]))


@pytest.mark.parametrize("begin, end, words, expected", [
    ("hot", "dot", WORDS, 2),                    # one step
    ("hit", "cog", [], 0),
    ("abc", "abd", ["abd"], 2),
    ("hit", "hot", ["hit", "hot"], 2),           # begin also in the list
    ("aaa", "ccc", ["aab", "abb", "bbb", "ccc"], 0),  # no link into ccc
])
def test_edge_cases(load, begin, end, words, expected):
    m = load("ex12_word_ladder_clone_graph")
    assert m.solve(begin, end, words) == expected
    assert m.ladder_bidirectional(begin, end, words) == expected
    assert m.ladder_brute(begin, end, words) == expected


def test_begin_equals_end(load):
    m = load("ex12_word_ladder_clone_graph")
    assert m.ladder_bidirectional("hot", "hot", WORDS) == 1
    assert m.ladder_bidirectional("hit", "hit", WORDS) == 0     # end not in the list
    assert m.solve("hot", "hot", WORDS) == 1                    # one-word path [hot]
    assert m.ladder_path("hot", "hot", WORDS) == ["hot"]


def test_random_dictionaries(load):
    m = load("ex12_word_ladder_clone_graph")
    rng = random.Random(1612)
    for _ in range(300):
        size = rng.randint(1, 3)
        words = sorted({"".join(rng.choice("abc") for _ in range(size)) for _ in range(rng.randint(1, 15))})
        begin = "".join(rng.choice("abc") for _ in range(size))
        end = rng.choice(words)
        if begin == end:
            continue
        expected = m.ladder_brute(begin, end, words)
        assert m.solve(begin, end, words) == expected
        assert m.ladder_bidirectional(begin, end, words) == expected


def test_bidirectional_expands_fewer(load):
    m = load("ex12_word_ladder_clone_graph")
    big = [""]
    for _ in range(6):
        big = [w + ch for w in big for ch in "abcd"]
    assert m.ladder_bidirectional("aaaaaa", "dddddd", big) == 7
    assert m.count_expanded("aaaaaa", "dddddd", big, True) < m.count_expanded("aaaaaa", "dddddd", big, False)


def _all_nodes(node):
    seen, stack = {id(node): node}, [node]
    while stack:
        for nb in stack.pop().neighbors:
            if id(nb) not in seen:
                seen[id(nb)] = nb
                stack.append(nb)
    return seen


@pytest.mark.parametrize("adj", [
    [[2, 4], [1, 3], [2, 4], [1, 3]],
    [[]],
    [[2], [1]],
    [[2, 3, 4], [1, 3], [1, 2, 4], [1, 3]],
])
def test_clone_graph(load, adj):
    m = load("ex12_word_ladder_clone_graph")
    original = m.build_graph(adj)
    copy = m.clone_graph(original)
    assert m.to_adj(copy) == adj
    assert not set(_all_nodes(original)) & set(_all_nodes(copy))   # no shared objects


def test_clone_none(load):
    m = load("ex12_word_ladder_clone_graph")
    assert m.clone_graph(None) is None
