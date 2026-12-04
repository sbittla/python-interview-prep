import random

import pytest

NAME = "ex124_fewest_clips_to_cover"


def test_examples(load):
    m = load(NAME)
    assert m.solve([[0, 2], [4, 6], [8, 10], [1, 9], [1, 5], [5, 9]], 10) == 3
    assert m.solve([[0, 1], [1, 2]], 5) == -1
    assert m.solve([[0, 4], [2, 8]], 5) == 2


@pytest.mark.parametrize("clips, T, expected", [
    ([], 0, 0),
    ([[1, 3]], 0, 0),
    ([[1, 5]], 3, -1),                   # nothing starts at 0
    ([[0, 3], [4, 9]], 9, -1),           # gap in the middle
    ([[0, 2], [2, 4]], 4, 2),            # touching clips
    ([[5, 5], [0, 5]], 5, 1),
    ([[0, 100]], 7, 1),
])
def test_edge_cases(load, clips, T, expected):
    m = load(NAME)
    assert m.solve(clips, T) == expected
    assert m.minimal(clips, T) == expected
    assert m.brute_force(clips, T) == expected


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(124)
    for _ in range(500):
        T = rng.randint(0, 12)
        clips = []
        for _ in range(rng.randint(0, 8)):
            s = rng.randint(0, 12)
            clips.append([s, s + rng.randint(0, 5)])
        expected = m.brute_force(clips, T)
        assert m.solve(clips, T) == expected
        assert m.minimal(clips, T) == expected
