import itertools

import numpy as np
import pytest


@pytest.mark.parametrize("s1, s2", [
    ((3, 1), (1, 4)), ((8, 1, 6, 1), (7, 1, 5)), ((5,), ()), ((), ()), ((0,), (1,)),
    ((1,), (0,)), ((2, 3), (3,)), ((3,), (3, 1)), ((4, 1), (3,)),
])
def test_broadcast_shape_matches_numpy(load, s1, s2):
    m = load("ex03_broadcasting")
    assert m.broadcast_shape(s1, s2) == np.broadcast_shapes(s1, s2)


@pytest.mark.parametrize("s1, s2", [((2, 3), (2,)), ((3,), (4,)), ((0,), (2,)), ((2, 1), (8, 4, 3))])
def test_broadcast_shape_incompatible(load, s1, s2):
    m = load("ex03_broadcasting")
    with pytest.raises(ValueError):
        m.broadcast_shape(s1, s2)


def test_broadcast_shape_exhaustive_small(load):
    m = load("ex03_broadcasting")
    dims = [(), (1,), (2,), (1, 2), (2, 1), (3, 2), (2, 2, 1), (1, 1, 2)]
    for s1, s2 in itertools.product(dims, repeat=2):
        try:
            ref = np.broadcast_shapes(s1, s2)
        except ValueError:
            with pytest.raises(ValueError):
                m.broadcast_shape(s1, s2)
        else:
            assert m.broadcast_shape(s1, s2) == ref


def test_standardize_columns(load):
    m = load("ex03_broadcasting")
    rng = np.random.default_rng(3)
    X = rng.normal(5, 3, size=(50, 4))
    Z = m.standardize_columns(X)
    assert Z.shape == X.shape
    assert np.allclose(Z.mean(axis=0), 0) and np.allclose(Z.std(axis=0), 1)


def test_standardize_constant_columns_are_exact_zeros(load):
    m = load("ex03_broadcasting")
    X = np.array([[0.1, 1.0, 7.0], [0.1, 2.0, 7.0], [0.1, 3.0, 7.0]])
    assert X.std(axis=0)[0] != 0                            # the rounding trap is real
    with np.errstate(all="raise"):
        Z = m.standardize_columns(X)
    assert np.array_equal(Z[:, 0], np.zeros(3)) and np.array_equal(Z[:, 2], np.zeros(3))
    assert np.all(np.isfinite(Z))


def test_standardize_single_row_and_empty(load):
    m = load("ex03_broadcasting")
    assert np.array_equal(m.standardize_columns(np.array([[1.0, 2.0]])), [[0.0, 0.0]])
    assert m.standardize_columns(np.empty((0, 3))).shape == (0, 3)


def test_outer_op_all_rungs(load):
    m = load("ex03_broadcasting")
    a, b = np.array([1, 2]), np.array([10, 20, 30])
    assert m.outer_op(a, b, np.add).tolist() == [[11, 21, 31], [12, 22, 32]]
    rng = np.random.default_rng(4)
    a, b = rng.normal(size=7), rng.normal(size=5)
    for op in (np.add, np.subtract, np.multiply, np.maximum):
        ref = m.outer_op_loop(a, b, op)
        assert np.allclose(m.outer_op(a, b, op), ref)
        assert np.allclose(m.outer_op_tile(a, b, op), ref)
    assert m.outer_op(np.array([]), b, np.add).shape == (0, 5)


def test_column_vs_row_vector_shapes():
    v = np.array([1, 2, 3])
    assert (v + v.reshape(3, 1)).shape == (3, 3)            # (3,) + (3, 1) broadcasts
    assert (v + v).shape == (3,)
