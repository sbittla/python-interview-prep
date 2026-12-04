import numpy as np
import pytest


def test_example(load):
    m = load("ex12_schedules_clipping")
    assert [round(m.warmup_cosine(s, 2, 6, 1.0), 3) for s in range(6)] == [0.5, 1.0, 0.854, 0.5, 0.146, 0.0]


def test_warmup_cosine_shape(load):
    m = load("ex12_schedules_clipping")
    lrs = [m.warmup_cosine(s, 10, 100, 0.1) for s in range(100)]
    assert lrs[0] == pytest.approx(0.01) and lrs[9] == pytest.approx(0.1)
    assert all(a < b for a, b in zip(lrs[:9], lrs[1:10]))
    assert all(a >= b for a, b in zip(lrs[9:], lrs[10:]))
    assert lrs[-1] == pytest.approx(0.0, abs=1e-15) and lrs[-2] > 0


@pytest.mark.parametrize("warmup, total", [(0, 10), (10, 10)])
def test_warmup_cosine_invalid(load, warmup, total):
    m = load("ex12_schedules_clipping")
    with pytest.raises(ValueError):
        m.warmup_cosine(0, warmup, total, 1.0)


def test_step_decay(load):
    m = load("ex12_schedules_clipping")
    assert [m.step_decay(s, 0.1, 0.5, 10) for s in (0, 9, 10, 25)] == pytest.approx([0.1, 0.1, 0.05, 0.025])


def test_clip_by_global_norm_keeps_direction(load):
    m = load("ex12_schedules_clipping")
    grads = [np.array([3.0, 0.1]), np.array([[4.0]])]
    clipped, n = m.clip_by_global_norm(grads, 1.0)
    flat = np.concatenate([g.ravel() for g in clipped])
    orig = np.concatenate([g.ravel() for g in grads])
    assert n == pytest.approx(np.linalg.norm(orig))
    assert np.linalg.norm(flat) == pytest.approx(1.0)
    assert np.allclose(flat / np.linalg.norm(flat), orig / np.linalg.norm(orig))
    assert clipped[1].shape == (1, 1)
    assert grads[0][0] == 3.0                                     # inputs not modified


def test_clip_below_threshold_and_zero(load):
    m = load("ex12_schedules_clipping")
    g = [np.array([0.3, 0.4])]
    out, n = m.clip_by_global_norm(g, 1.0)
    assert np.array_equal(out[0], g[0]) and n == pytest.approx(0.5)
    with np.errstate(all="raise"):
        out, n = m.clip_by_global_norm([np.zeros(3)], 1.0)
    assert n == 0.0 and np.array_equal(out[0], np.zeros(3))


def test_clip_by_value_changes_direction(load):
    m = load("ex12_schedules_clipping")
    out = m.clip_by_value([np.array([3.0, 0.1, -5.0])], 1.0)[0]
    assert out.tolist() == [1.0, 0.1, -1.0]
    orig = np.array([3.0, 0.1, -5.0])
    assert out @ orig / (np.linalg.norm(out) * np.linalg.norm(orig)) < 0.99


def test_clipping_stops_quartic_divergence(load):
    m = load("ex12_schedules_clipping")
    assert m.quartic_descent(5.0, 0.1, 200) == float("inf")
    w = m.quartic_descent(5.0, 0.1, 200, max_norm=1.0)
    assert 0 < w < 0.5


def test_decaying_lr_beats_constant_same_start(load):
    m = load("ex12_schedules_clipping")
    rng = np.random.default_rng(0)
    X = rng.normal(size=(500, 3))
    y = X @ np.array([2.0, -3.0, 0.5]) + 4.0 + 0.5 * rng.normal(size=500)
    closed = np.linalg.lstsq(np.hstack([X, np.ones((500, 1))]), y, rcond=None)[0]
    gap = lambda fn: np.mean([np.max(np.abs(m.sgd_with_schedule(X, y, fn, seed=s) - closed)) for s in range(10)])
    const = gap(lambda t: 0.1)
    assert gap(lambda t: m.step_decay(t, 0.1, 0.5, 100)) < 0.5 * const
    assert gap(lambda t: m.warmup_cosine(t, 20, 600, 0.1)) < 0.5 * const
