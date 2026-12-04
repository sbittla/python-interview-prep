import numpy as np
import pytest


def test_example_and_rungs(load):
    m = load("ex08_one_hot")
    Y = m.one_hot(np.array([2, 0]), 3)
    assert Y.tolist() == [[0.0, 0.0, 1.0], [1.0, 0.0, 0.0]]
    rng = np.random.default_rng(8)
    labels = rng.integers(0, 7, size=200)
    Y = m.one_hot(labels, 7)
    assert np.array_equal(Y, m.one_hot_loop(labels, 7))
    assert np.array_equal(Y, np.eye(7)[labels])
    assert np.array_equal(Y.sum(axis=1), np.ones(200))
    assert np.array_equal(m.from_one_hot(Y), labels)


def test_empty_and_list_input(load):
    m = load("ex08_one_hot")
    assert m.one_hot(np.array([], dtype=int), 4).shape == (0, 4)
    assert m.one_hot([1, 1], 2).tolist() == [[0.0, 1.0], [0.0, 1.0]]


@pytest.mark.parametrize("labels", [[0, 3], [-1, 0], [5]])
def test_out_of_range(load, labels):
    m = load("ex08_one_hot")
    with pytest.raises(ValueError):
        m.one_hot(np.array(labels), 3)


def test_float_labels_rejected_not_truncated(load):
    m = load("ex08_one_hot")
    with pytest.raises(ValueError):
        m.one_hot(np.array([1.7, 0.0]), 3)


def test_encode_categories_round_trip(load):
    m = load("ex08_one_hot")
    codes, cats = m.encode_categories(np.array(["b", "a", "b"]))
    assert codes.tolist() == [1, 0, 1] and cats.tolist() == ["a", "b"]
    vals = np.array(["red", "green", "red", "blue", "green"])
    codes, cats = m.encode_categories(vals)
    assert codes.shape == (5,)
    assert np.array_equal(cats[codes], vals)
    assert list(cats) == sorted(set(vals))
    codes, cats = m.encode_categories(np.array([30, 10, 30]))
    assert codes.tolist() == [1, 0, 1]
