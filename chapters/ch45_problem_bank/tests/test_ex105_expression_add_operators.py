import random

import pytest

NAME = "ex105_expression_add_operators"


def test_examples(load):
    m = load(NAME)
    assert m.solve("123", 6) == ["1*2*3", "1+2+3"]
    assert m.solve("232", 8) == ["2*3+2", "2+3*2"]
    assert m.solve("105", 5) == ["1*0+5", "10-5"]


@pytest.mark.parametrize("num, target, expected", [
    ("00", 0, ["0*0", "0+0", "0-0"]), ("7", 7, ["7"]), ("7", 3, []),
    ("3456237490", 9191, []), ("10", 10, ["10"]), ("2147483648", -2147483648, []),
])
def test_edge_cases(load, num, target, expected):
    m = load(NAME)
    assert m.solve(num, target) == expected
    assert m.minimal(num, target) == expected


def test_results_evaluate_to_target(load):
    m = load(NAME)
    for expr in m.solve("123456789", 100):
        assert m._evaluate(expr) == 100
    assert len(m.solve("123456789", 100)) == 78


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(105)
    for _ in range(150):
        num = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 6)))
        target = rng.randint(-30, 60)
        expected = m.brute_force(num, target)
        assert m.solve(num, target) == expected
        assert m.minimal(num, target) == expected
