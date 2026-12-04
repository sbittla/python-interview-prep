import pytest


def test_examples(load):
    m = load("ex06_combination_sum")
    assert m.solve([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]
    assert m.solve([2, 3, 5], 8) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
    assert m.solve([2], 1) == []


@pytest.mark.parametrize("cands, target", [([7, 3, 2], 18), ([5, 10, 25], 50), ([4, 6], 3)])
def test_matches_brute_force(load, cands, target):
    m = load("ex06_combination_sum")
    got = m.solve(cands, target)
    assert got == m.brute_force(cands, target)
    assert all(sum(c) == target for c in got)


def test_random_against_brute_force(load):
    import random
    m = load("ex06_combination_sum")
    rng = random.Random(18)
    for _ in range(60):
        cands = rng.sample(range(2, 15), rng.randint(1, 5))
        snapshot = cands[:]
        target = rng.randint(1, 25)
        got = m.solve(cands, target)
        assert cands == snapshot                       # input not sorted in place
        assert got == m.brute_force(cands, target), (cands, target)
        assert all(c == sorted(c) for c in got)
        assert len({tuple(c) for c in got}) == len(got)
