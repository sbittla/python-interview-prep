import random

import pytest

NAME = "ex102_all_parenthesisations"


def test_examples(load):
    m = load(NAME)
    assert m.solve("2-1-1") == [0, 2]
    assert m.solve("2*3-4*5") == [-34, -14, -10, -10, 10]
    assert m.solve("42") == [42]


@pytest.mark.parametrize("expr, expected", [("10+5", [15]), ("0", [0]), ("1+2+3+4", [10] * 5), ("99*99", [9801])])
def test_edge_cases(load, expr, expected):
    m = load(NAME)
    assert m.solve(expr) == expected
    assert m.minimal(expr) == expected


def test_catalan_count(load):
    m = load(NAME)
    catalan = [1, 1, 2, 5, 14, 42, 132, 429]
    for ops in range(8):
        expr = "+".join(["1"] * (ops + 1))
        assert len(m.solve(expr)) == catalan[ops]


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(102)
    for _ in range(150):
        nums = [str(rng.randint(0, 99)) for _ in range(rng.randint(1, 6))]
        expr = nums[0] + "".join(rng.choice("+-*") + x for x in nums[1:])
        expected = m.brute_force(expr)
        assert m.solve(expr) == expected
        assert m.minimal(expr) == expected
