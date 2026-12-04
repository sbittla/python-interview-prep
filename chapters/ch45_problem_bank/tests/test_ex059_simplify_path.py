import random

import pytest

NAME = "ex059_simplify_path"


def test_examples(load):
    m = load(NAME)
    assert m.solve("/home//user/./docs/../") == "/home/user"
    assert m.solve("/../") == "/"
    assert m.solve("/a/.../b/..") == "/a/..."


@pytest.mark.parametrize("path, expected", [
    ("/", "/"),
    ("//a//b/", "/a/b"),
    ("/a/./b/../../c/", "/c"),
    ("/.", "/"),
    ("/.hidden/x/..", "/.hidden"),
    ("/../../a", "/a"),
])
def test_edge_cases(load, path, expected):
    m = load(NAME)
    assert m.solve(path) == expected
    assert m.minimal(path) == expected


def test_random_matches_library(load):
    m = load(NAME)
    rng = random.Random(59)
    pieces = ["a", "b", ".", "..", "...", "", ".x"]
    for _ in range(2000):
        path = "/" + "/".join(rng.choice(pieces) for _ in range(rng.randint(0, 8)))
        expected = m.brute_force(path)
        assert m.solve(path) == expected
        assert m.minimal(path) == expected
