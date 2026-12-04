import numpy as np
import pytest


@pytest.mark.parametrize("scores, k, ids", [
    ([0.2, 0.9, 0.5, 0.9], 2, [1, 3]),
    ([0.9, 0.5, 0.5, 0.5], 2, [0, 1]),                       # tie straddles the boundary
    ([0.6, 0.9, 0.8, 0.2, 0.3, 0.9, 0.0, 0.8], 3, [1, 5, 2]),
    ([0.2, 0.9], 5, [1, 0]),                                 # k > N
    ([0.2, 0.9], 0, []), ([0.2, 0.9], -1, []), ([], 3, []),
    ([0.0, 0.0, 0.0], 2, [0, 1]),
    ([-1.0, -0.5], 1, [1]),
])
def test_topk_cases(load, scores, k, ids):
    m = load("ex08_topk_similarity_search")
    s = np.array(scores, dtype=float)
    assert [i for i, _ in m.topk(s, k)] == ids
    assert [i for i, _ in m.topk_sort(s, k)] == ids


def test_topk_matches_sort_with_heavy_ties(load):
    m = load("ex08_topk_similarity_search")
    rng = np.random.default_rng(38)
    for _ in range(50):
        s = np.round(rng.random(rng.integers(1, 60)), 1)
        for k in (1, 3, 10, 100):
            assert m.topk(s, k) == m.topk_sort(s, k)


def test_nan_rejected(load):
    m = load("ex08_topk_similarity_search")
    with pytest.raises(ValueError):
        m.topk(np.array([0.1, np.nan]), 1)
    with pytest.raises(ValueError):
        m.topk_sort(np.array([np.nan]), 1)


def test_search_batch_zero_and_duplicates(load):
    m = load("ex08_topk_similarity_search")
    rng = np.random.default_rng(0)
    D = rng.standard_normal((300, 16)); D[40] = D[3]; D[7] = 0
    Q = rng.standard_normal((3, 16)); Q[0] = 2 * D[3]; Q[2] = 0
    res = m.search(Q, D, 4)
    assert len(res) == 3 and all(len(r) == 4 for r in res)
    assert [i for i, _ in res[0][:2]] == [3, 40]
    assert res[0][0][1] == pytest.approx(1.0)
    assert res[2] == [(0, 0.0), (1, 0.0), (2, 0.0), (3, 0.0)]
    assert m.search(D[5], D, 1)[0][0][0] == 5                  # 1-D query accepted
    S = m.l2_normalize(Q) @ m.l2_normalize(D).T
    for r in range(3):
        assert res[r] == m.topk_sort(S[r], 4)


def test_streaming_matches_batch(load):
    m = load("ex08_topk_similarity_search")
    rng = np.random.default_rng(5)
    D = rng.standard_normal((1000, 8)); q = rng.standard_normal(8)
    want = m.search(q, D, 7)[0]
    for size in (1, 64, 999, 5000):
        got = m.topk_streaming(q, ((s, D[s:s + size]) for s in range(0, 1000, size)), 7)
        assert [i for i, _ in got] == [i for i, _ in want]
        assert np.allclose([v for _, v in got], [v for _, v in want], rtol=0, atol=1e-12)
    assert m.topk_streaming(q, iter([]), 3) == []
    assert m.topk_streaming(q, [(0, D)], 0) == []


def test_streaming_tie_rule(load):
    m = load("ex08_topk_similarity_search")
    D = np.array([[1.0, 0.0]] * 5)
    got = m.topk_streaming(np.array([1.0, 0.0]), [(0, D[:2]), (2, D[2:])], 3)
    assert [i for i, _ in got] == [0, 1, 2]
