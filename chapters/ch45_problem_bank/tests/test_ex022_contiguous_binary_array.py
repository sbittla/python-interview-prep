import random

import pytest

NAME = "ex022_contiguous_binary_array"


def test_examples(load):
    m = load(NAME)
    assert m.solve([0, 1]) == 2
    assert m.solve([0, 1, 0]) == 2
    assert m.solve([0, 0, 1, 0, 0, 0, 1, 1]) == 6


@pytest.mark.parametrize("bits, expected, span", [
    ([], 0, None), ([1, 1, 1], 0, None), ([0], 0, None), ([1, 0, 1, 0, 1, 1, 0, 0], 8, (0, 7)),
    ([0, 0, 0, 1], 2, (2, 3)), ([0, 1, 0], 2, (0, 1)),
])
def test_edge_cases(load, bits, expected, span):
    m = load(NAME)
    assert m.solve(bits) == expected
    assert m.minimal(bits) == expected
    assert m.longest_span(bits) == span


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(22)
    for _ in range(600):
        bits = [rng.randint(0, 1) for _ in range(rng.randint(0, 14))]
        assert m.solve(bits) == m.brute_force(bits)
        assert m.minimal(bits) == m.brute_force(bits)
        assert m.longest_span(bits) == m.brute_force_span(bits)
