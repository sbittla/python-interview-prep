import numpy as np
import pytest


def test_examples(load):
    m = load("ex12_linear_solve")
    A, b = np.array([[2.0, 1.0], [1.0, 3.0]]), np.array([3.0, 5.0])
    assert np.allclose(m.solve_system(A, b), [0.8, 1.4])
    assert np.allclose(m.fit_line(np.array([0.0, 1.0, 2.0]), np.array([1.0, 3.0, 5.0])), (2.0, 1.0))


@pytest.mark.parametrize("n", [1, 3, 10, 40])
def test_all_solvers_agree_on_random(load, n):
    m = load("ex12_linear_solve")
    rng = np.random.default_rng(n)
    A = rng.normal(size=(n, n)) + n * np.eye(n)          # well conditioned
    b = rng.normal(size=n)
    x = m.solve_system(A, b)
    assert np.allclose(A @ x, b)
    assert np.allclose(m.gauss_solve(A, b), x)
    assert np.allclose(m.cramer_solve(A, b), x)


def test_gauss_needs_pivoting(load):
    m = load("ex12_linear_solve")
    A = np.array([[0.0, 1.0], [1.0, 0.0]])               # zero on the first pivot
    assert np.allclose(m.gauss_solve(A, np.array([2.0, 3.0])), [3.0, 2.0])
    A0 = np.array([[1.0, 2.0], [3.0, 4.0]])
    m.gauss_solve(A0, np.array([1.0, 1.0]))
    assert A0.tolist() == [[1.0, 2.0], [3.0, 4.0]]       # input not modified


@pytest.mark.parametrize("fn", ["solve_system", "gauss_solve", "cramer_solve"])
def test_singular_raises(load, fn):
    m = load("ex12_linear_solve")
    with pytest.raises(ValueError):
        getattr(m, fn)(np.array([[1.0, 2.0], [2.0, 4.0]]), np.array([1.0, 2.0]))


def test_ill_conditioned_and_non_square(load):
    m = load("ex12_linear_solve")
    H = 1.0 / (np.arange(1, 14)[:, None] + np.arange(13)[None, :])   # Hilbert(13): cond ~ 1e18
    with pytest.raises(ValueError):
        m.solve_system(H, np.ones(13))
    with pytest.raises(ValueError):
        m.solve_system(np.ones((2, 3)), np.ones(2))


def test_least_squares_recovers_line(load):
    m = load("ex12_linear_solve")
    rng = np.random.default_rng(5)
    x = np.linspace(0, 10, 200)
    y = 2.5 * x - 1.0 + rng.normal(0, 0.1, size=x.size)
    slope, icpt = m.fit_line(x, y)
    assert abs(slope - 2.5) < 0.02 and abs(icpt + 1.0) < 0.1
    X = np.column_stack([x, np.ones_like(x)])
    assert np.allclose(m.normal_equation(X, y), [slope, icpt])
