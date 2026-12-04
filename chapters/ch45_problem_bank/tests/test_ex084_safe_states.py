import random

import pytest

NAME = "ex084_safe_states"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[1, 2], [2, 3], [5], [0], [5], [], []]) == [2, 4, 5, 6]
    assert m.solve([[0]]) == []
    assert m.solve([[], [0, 2], [3], []]) == [0, 1, 2, 3]


@pytest.mark.parametrize(
    "graph, expected",
    [
        ([[1, 1], [2], []], [0, 1, 2]),
        ([[1], [2], [1], [0]], []),
        ([[]], [0]),
        ([[1, 2], [], [2]], [1]),
    ],
)
def test_edge_cases(load, graph, expected):
    m = load(NAME)
    assert m.solve(graph) == expected
    assert m.minimal(graph) == expected
    assert m.three_colour(graph) == expected


def test_deep_chain(load):
    m = load(NAME)
    chain = [[i + 1] for i in range(9_999)] + [[]]
    assert len(m.solve(chain)) == 10_000
    assert len(m.three_colour(chain)) == 10_000
    looped = chain[:-1] + [[0]]
    assert m.solve(looped) == [] and m.three_colour(looped) == []


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(84)
    for _ in range(400):
        n = rng.randint(1, 8)
        graph = [[rng.randrange(n) for _ in range(rng.choice([0, 0, 1, 1, 2, 3]))] for _ in range(n)]
        expected = m.brute_force(graph)
        assert m.solve(graph) == expected
        assert m.minimal(graph) == expected
        assert m.three_colour(graph) == expected
