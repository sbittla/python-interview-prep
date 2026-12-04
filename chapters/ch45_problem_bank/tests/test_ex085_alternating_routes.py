import random

import pytest

NAME = "ex085_alternating_routes"


def test_examples(load):
    m = load(NAME)
    assert m.solve(3, [(0, 1), (1, 2)], []) == [0, 1, -1]
    assert m.solve(3, [(0, 1)], [(1, 2)]) == [0, 1, 2]
    assert m.solve(3, [(0, 1)], [(2, 1)]) == [0, 1, -1]


@pytest.mark.parametrize(
    "n, red, blue, expected",
    [
        (1, [], [], [0]),
        (2, [(0, 0)], [(0, 1)], [0, 1]),
        (2, [(0, 0), (0, 1)], [], [0, 1]),
        (3, [(0, 1), (1, 1)], [(1, 2)], [0, 1, 2]),
        (4, [(0, 1), (2, 3)], [(1, 2), (0, 2)], [0, 1, 1, 2]),
    ],
)
def test_edge_cases(load, n, red, blue, expected):
    m = load(NAME)
    assert m.solve(n, red, blue) == expected
    assert m.minimal(n, red, blue) == expected


def test_parity_needs_both_states(load):
    m = load(NAME)
    # Station 2 is first reached via blue (0->2), but continuing to 3 needs arriving by red.
    red = [(0, 1), (1, 2)]
    blue = [(0, 2), (2, 3), (0, 1)]
    assert m.solve(4, red, blue) == m.brute_force(4, red, blue)


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(85)
    for _ in range(400):
        n = rng.randint(1, 7)
        red = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 10))]
        blue = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 10))]
        expected = m.brute_force(n, red, blue)
        assert m.solve(n, red, blue) == expected
        assert m.minimal(n, red, blue) == expected
