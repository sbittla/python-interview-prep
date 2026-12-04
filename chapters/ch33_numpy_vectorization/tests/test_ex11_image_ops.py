import numpy as np
import pytest


@pytest.fixture
def img():
    return np.random.default_rng(11).integers(0, 256, size=(5, 6, 3), dtype=np.uint8)


def test_grayscale(load, img):
    m = load("ex11_image_ops")
    g = m.to_grayscale(img)
    assert g.shape == (5, 6) and g.dtype == np.float64
    loop = [[0.299 * int(p[0]) + 0.587 * int(p[1]) + 0.114 * int(p[2]) for p in row] for row in img]
    assert np.allclose(g, loop)
    assert np.isclose(m.to_grayscale(np.full((1, 1, 3), 255, np.uint8))[0, 0], 255.0)


@pytest.mark.parametrize("delta, expected", [(10, [255, 20, 10]), (-20, [230, 0, 0]),
                                             (0, [250, 10, 0]), (40_000, [255, 255, 255]),
                                             (-40_000, [0, 0, 0])])
def test_brightness_clips_without_wrap(load, delta, expected):
    m = load("ex11_image_ops")
    out = m.adjust_brightness(np.array([[[250, 10, 0]]], dtype=np.uint8), delta)
    assert out.dtype == np.uint8 and out[0, 0].tolist() == expected


def test_uint8_wraps_in_numpy2():
    px = np.array([250], dtype=np.uint8)
    assert (px + 10).tolist() == [4]                    # Python int is "weak": stays uint8
    with pytest.raises(OverflowError):
        px + 300


def test_avg_pool_all_rungs_and_odd_crop(load, img):
    m = load("ex11_image_ops")
    g = m.to_grayscale(img)
    p = m.avg_pool_2x2(g)
    assert p.shape == (2, 3)
    assert np.allclose(p, m.avg_pool_loop(g)) and np.allclose(p, m.avg_pool_rows(g))
    assert m.avg_pool_2x2(np.arange(16.0).reshape(4, 4)).tolist() == [[2.5, 4.5], [10.5, 12.5]]
    assert m.avg_pool_2x2(np.ones((1, 5))).shape == (0, 2)


def test_normalize_channels(load, img):
    m = load("ex11_image_ops")
    n = m.normalize_channels(img)
    assert n.dtype == np.float32 and n.shape == img.shape
    assert np.allclose(n.mean(axis=(0, 1)), 0, atol=1e-5) and np.allclose(n.std(axis=(0, 1)), 1, atol=1e-5)
    flat = img.copy()
    flat[..., 1] = 77                                   # constant channel -> zeros, no NaN
    out = m.normalize_channels(flat)
    assert np.all(out[..., 1] == 0) and np.all(np.isfinite(out))


def test_to_chw(load, img):
    m = load("ex11_image_ops")
    c = m.to_chw(img)
    assert c.shape == (3, 5, 6) and c.flags["C_CONTIGUOUS"]
    assert np.array_equal(c.transpose(1, 2, 0), img)
