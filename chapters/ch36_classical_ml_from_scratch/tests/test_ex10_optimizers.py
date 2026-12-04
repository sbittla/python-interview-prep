import numpy as np
import pytest


def test_example(load):
    m = load("ex10_optimizers")
    assert m.Adam(lr=0.1).step(np.array([1.0]), np.array([50.0])).round(6).tolist() == [0.9]


def test_adam_first_step_bias_correction(load):
    m = load("ex10_optimizers")
    g = np.array([50.0, -0.001, 3.0])
    step = m.Adam(lr=0.1).step(np.zeros(3), g)
    assert np.allclose(step, -0.1 * np.sign(g), atol=1e-4)
    raw = m.Adam(lr=0.1, bias_correction=False).step(np.zeros(3), g)
    assert np.allclose(raw[[0, 2]], -0.1 * np.sign(g[[0, 2]]) * 0.1 / np.sqrt(0.001), rtol=1e-5)


def test_adam_and_rmsprop_ignore_gradient_scale(load):
    m = load("ex10_optimizers")
    for make in (lambda: m.Adam(0.05), lambda: m.RMSprop(0.05)):
        a, b = make(), make()
        wa = wb = np.array([1.0, -2.0])
        for _ in range(20):
            wa = a.step(wa, m.quad_grad(wa))
            wb = b.step(wb, 1000.0 * m.quad_grad(wb))
        assert np.allclose(wa, wb, atol=1e-6)


def test_momentum_beta_zero_is_sgd(load):
    m = load("ex10_optimizers")
    p1 = m.minimise(m.Momentum(0.02, beta=0.0), m.quad_grad, [3.0, 1.0], 30)
    p2 = m.minimise(m.SGD(0.02), m.quad_grad, [3.0, 1.0], 30)
    assert np.allclose(p1[-1], p2[-1])


@pytest.mark.parametrize("name, make", [
    ("sgd", lambda m: m.SGD(0.039)), ("momentum", lambda m: m.Momentum(0.039, 0.9)),
    ("heavy-ball", lambda m: m.Momentum(0.0614, 0.566)), ("rmsprop", lambda m: m.RMSprop(0.06)),
    ("adam", lambda m: m.Adam(0.3))])
def test_all_converge_on_quadratic(load, name, make):
    m = load("ex10_optimizers")
    path = m.minimise(make(m), m.quad_grad, [10.0, 1.0], 500)
    assert m.quad(path[-1]) < 1e-10


def test_momentum_faster_than_sgd_at_same_lr(load):
    m = load("ex10_optimizers")
    sgd = m.steps_to(m.minimise(m.SGD(0.039), m.quad_grad, [10.0, 1.0], 500))
    mom = m.steps_to(m.minimise(m.Momentum(0.039, 0.9), m.quad_grad, [10.0, 1.0], 500))
    assert mom < sgd


def test_sgd_diverges_past_two_over_lambda_max(load):
    m = load("ex10_optimizers")
    path = m.minimise(m.SGD(0.041), m.quad_grad, [10.0, 1.0], 300)
    assert m.quad(path[-1]) > 1e6
    assert m.steps_to(path) is None


def test_adamw_decay_without_gradient_is_exact(load):
    m = load("ex10_optimizers")
    opt, w = m.Adam(lr=0.01, weight_decay=0.1, decoupled=True), np.array([2.0])
    for _ in range(50):
        w = opt.step(w, np.zeros(1))
    assert w[0] == pytest.approx(2.0 * (1 - 0.001) ** 50)


def test_adam_l2_decays_unevenly(load):
    m = load("ex10_optimizers")
    l2, aw = m.Adam(lr=0.01, weight_decay=0.1, decoupled=False), m.Adam(lr=0.01, weight_decay=0.1)
    wl = ww = np.ones(2)
    for t in range(200):
        g = np.array([100.0 * (-1) ** t, 0.0])
        wl, ww = l2.step(wl, g), aw.step(ww, g)
    assert wl[0] > 0.95 and wl[1] < 0.1                  # noisy weight barely decayed, idle one crushed
    assert abs(ww[0] - ww[1]) < 0.05


def test_minibatch_training_approaches_closed_form(load):
    m = load("ex10_optimizers")
    rng = np.random.default_rng(2)
    X = rng.normal(size=(300, 3))
    y = X @ np.array([1.0, 2.0, -1.0]) - 0.5 + 0.3 * rng.normal(size=300)
    closed = np.linalg.lstsq(np.hstack([X, np.ones((300, 1))]), y, rcond=None)[0]
    for opt in (m.SGD(0.01), m.Adam(0.01)):
        w, b = m.minibatch_linear_regression(opt, X, y, batch=16, epochs=60, seed=0)
        assert np.max(np.abs(np.r_[w, b] - closed)) < 0.05
