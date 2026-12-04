"""
Exercise 11 — Image-like Array Operations                        [Tier: ◆ Extended]
Chapter 33 · Pattern: axis manipulation / dtype safety / reshape pooling · Target time: 20 min

Problem
-------
Treat a ``uint8`` array of shape (H, W, 3) as an RGB image. Implement:

1. ``to_grayscale(img)`` → float (H, W): 0.299 R + 0.587 G + 0.114 B.
2. ``adjust_brightness(img, delta)`` → uint8 with values clipped to [0, 255] (no wrap-around).
3. ``avg_pool_2x2(gray)`` → (H//2, W//2) mean of each non-overlapping 2x2 block (crop odd edges).
4. ``normalize_channels(img)`` → float32 (H, W, 3), each channel standardised to mean 0, std 1.
5. ``to_chw(img)`` → (3, H, W) layout as deep-learning frameworks expect (``transpose``).

Examples
--------
>>> adjust_brightness(np.array([[[250, 10, 0]]], dtype=np.uint8), 10).tolist()
[[[255, 20, 10]]]

Constraints
-----------
- H, W up to 4096.

Hints
-----
- ``img @ np.array([0.299, 0.587, 0.114])`` contracts the last axis.
- Convert to a wider int (``int16``) before adding, then ``np.clip`` and cast back.
- ``g.reshape(H//2, 2, W//2, 2).mean(axis=(1, 3))``.
- ``img.mean(axis=(0, 1))`` gives one mean per channel.

Follow-ups
----------
- Why is ``img + 10`` on uint8 dangerous? (modular wrap-around: 250 + 10 = 4)
- How would you do 3x3 convolution? (``sliding_window_view`` + ``einsum``)
"""
from __future__ import annotations

import numpy as np

_LUMA = np.array([0.299, 0.587, 0.114])


def to_grayscale(img: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def adjust_brightness(img: np.ndarray, delta: int) -> np.ndarray:
    # Clamp delta first: int16 + a Python int outside int16's range raises OverflowError (NumPy 2).
    raise NotImplementedError("TODO")


def avg_pool_loop(gray):
    raise NotImplementedError("TODO")


def avg_pool_rows(gray):
    raise NotImplementedError("TODO")


def avg_pool_2x2(gray: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def normalize_channels(img: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def to_chw(img: np.ndarray) -> np.ndarray:
    raise NotImplementedError("TODO")


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    rng = np.random.default_rng(11)
    img = rng.integers(0, 256, size=(5, 6, 3), dtype=np.uint8)
    print("img shape/dtype:", img.shape, img.dtype)
    print("red channel:\n", img[:, :, 0], sep="")

    print("\n== uint8 wrap-around ==")
    px = np.array([[[250, 10, 0]]], dtype=np.uint8)
    print("px + 10 (wrong):", (px + 10).tolist(), "(NumPy 2 keeps uint8 and wraps)")
    try:
        px + 300
    except OverflowError as e:
        print("px + 300       : OverflowError:", e)
    print("adjust (right) :", adjust_brightness(px, 10).tolist())
    print("adjust -20     :", adjust_brightness(px, -20).tolist())
    print("adjust +40000  :", adjust_brightness(px, 40_000).tolist())

    gray = to_grayscale(img)
    print("\ngray (5x6):\n", gray, sep="")
    pooled = avg_pool_2x2(gray)
    print("pooled (2x3), odd row cropped:\n", pooled, sep="")
    print("pool loop agrees:", np.allclose(pooled, avg_pool_loop(gray)),
          " row loop agrees:", np.allclose(pooled, avg_pool_rows(gray)))

    norm = normalize_channels(img)
    print("\nnormalised dtype:", norm.dtype)
    print("per-channel mean:", norm.mean(axis=(0, 1)).round(4) + 0.0)
    print("per-channel std :", norm.std(axis=(0, 1)).round(4))

    chw = to_chw(img)
    print("\nCHW shape:", chw.shape, " same pixel:", chw[2, 1, 3] == img[1, 3, 2])
    print("flip horizontal first row R:", img[0, ::-1, 0])
    print("crop [1:3, 2:5] shape      :", img[1:3, 2:5].shape)
    batch = np.stack([img, img[::-1]])
    print("stacked batch NHWC shape   :", batch.shape)


if __name__ == "__main__":
    main()
