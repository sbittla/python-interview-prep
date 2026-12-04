import random

import pytest

FUNCS = ["leaderboard", "leaderboard_two_pass", "leaderboard_cmp"]


def recs(pairs):
    return [{"name": n, "score": s} for n, s in pairs]


CASES = [
    ([("cy", None), ("bo", 90), ("al", 90), ("di", 75), ("ab", None)],
     ["al", "bo", "di", "ab", "cy"]),
    ([], []),
    ([("b", None), ("a", None)], ["a", "b"]),             # all None
    ([("ed", 0), ("zz", None), ("al", -5)], ["ed", "al", "zz"]),   # 0 is a real score
    ([("x", 1)], ["x"]),
]


@pytest.mark.parametrize("func", FUNCS)
@pytest.mark.parametrize("pairs, expected", CASES)
def test_cases(load, func, pairs, expected):
    assert getattr(load("ex16_sort_with_none"), func)(recs(pairs)) == expected


def test_variants_agree_on_random_input(load):
    m = load("ex16_sort_with_none")
    rng = random.Random(16)
    for _ in range(200):
        names = rng.sample([f"p{i:02d}" for i in range(40)], rng.randint(0, 12))
        rows = recs([(n, rng.choice([None, 0, 1, 2, 3])) for n in names])
        ref = m.leaderboard(rows)
        assert m.leaderboard_two_pass(rows) == ref == m.leaderboard_cmp(rows)


def test_input_not_mutated(load):
    m = load("ex16_sort_with_none")
    rows = recs([("b", 1), ("a", None)])
    snapshot = [dict(r) for r in rows]
    for func in FUNCS:
        getattr(m, func)(rows)
    assert rows == snapshot


def test_buggy_version(load):
    m = load("ex16_sort_with_none")
    with pytest.raises(TypeError):
        m.buggy_leaderboard(recs([("a", None), ("b", 1)]))
    assert m.buggy_leaderboard(recs([("bo", 90), ("al", 90)])) == ["bo", "al"]   # ties not by name
