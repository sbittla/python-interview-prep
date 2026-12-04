import random
import string

import pytest

NAME = "ex008_zigzag_conversion"


def test_examples(load):
    m = load(NAME)
    assert m.solve("PAYPALISHIRING", 3) == "PAHNAPLSIIGYIR"
    assert m.solve("PAYPALISHIRING", 4) == "PINALSIGYAHRPI"
    assert m.solve("AB", 1) == "AB"


@pytest.mark.parametrize("s, rows, expected", [
    ("", 1, ""), ("", 3, ""), ("A", 5, "A"), ("ABC", 3, "ABC"), ("ABCDE", 2, "ACEBD"), ("ABCD", 1, "ABCD"),
])
def test_edge_cases(load, s, rows, expected):
    m = load(NAME)
    assert m.solve(s, rows) == expected
    assert m.minimal(s, rows) == expected


def test_random_matches_grid(load):
    m = load(NAME)
    rng = random.Random(8)
    for _ in range(400):
        s = "".join(rng.choice(string.ascii_letters) for _ in range(rng.randint(0, 20)))
        rows = rng.randint(1, 8)
        expected = m.grid(s, rows)
        assert sorted(expected) == sorted(s)
        assert m.row_buckets(s, rows) == expected
        assert m.solve(s, rows) == expected
        assert m.minimal(s, rows) == expected
