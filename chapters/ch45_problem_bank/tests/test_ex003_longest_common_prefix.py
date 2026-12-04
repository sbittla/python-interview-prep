import random

import pytest

NAME = "ex003_longest_common_prefix"


def test_examples(load):
    m = load(NAME)
    assert m.solve(["flower", "flow", "flight"]) == "fl"
    assert m.solve(["dog", "racecar", "car"]) == ""
    assert m.solve(["interview"]) == "interview"


@pytest.mark.parametrize("strs, expected", [
    ([], ""), ([""], ""), (["", "abc"], ""), (["abc", ""], ""), (["ab", "abc", "abcd"], "ab"),
    (["abcd", "abc", "ab"], "ab"), (["same", "same"], "same"), (["Ab", "ab"], ""),
])
def test_edge_cases(load, strs, expected):
    m = load(NAME)
    assert m.solve(strs) == expected
    assert m.minimal(strs) == expected


def test_random_matches_horizontal(load):
    m = load(NAME)
    rng = random.Random(3)
    for _ in range(400):
        base = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
        strs = [base[: rng.randint(0, len(base))] + "".join(rng.choice("ab") for _ in range(rng.randint(0, 3)))
                for _ in range(rng.randint(0, 5))]
        expected = m.horizontal(strs)
        assert m.solve(strs) == expected
        assert m.minimal(strs) == expected
