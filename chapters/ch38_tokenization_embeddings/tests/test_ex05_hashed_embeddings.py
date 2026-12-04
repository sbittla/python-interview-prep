import subprocess
import sys

import numpy as np
import pytest


def test_features(load):
    m = load("ex05_hashed_embeddings")
    assert m.features("Cat") == ["w:cat", "c:#ca", "c:cat", "c:at#"]
    assert m.features("") == [] and m.features("?!") == []
    assert m.features("a") == ["w:a", "c:#a#"]


def test_unit_norm_and_zero(load):
    m = load("ex05_hashed_embeddings")
    v = m.embed("the cat sleeps", 64)
    assert v.shape == (64,) and np.isclose(np.linalg.norm(v), 1.0)
    for t in ["", "  ", "?!"]:
        z = m.embed(t, 64)
        assert np.all(z == 0) and not np.isnan(z).any()
    with pytest.raises(ValueError):
        m.embed("x", 0)


def test_stable_across_processes(load):
    """Seeded check: the vector must not depend on PYTHONHASHSEED."""
    m = load("ex05_hashed_embeddings")
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import ex05_hashed_embeddings as e;"
            "print(e.stable_hash('w:cat'), e.embed('the cat', 16).round(6).tolist())")
    folder = str(__import__("pathlib").Path(m.__file__).parent)
    outs = set()
    for seed in ["1", "2"]:
        env = dict(__import__("os").environ, PYTHONHASHSEED=seed)
        outs.add(subprocess.run([sys.executable, "-c", code, folder], capture_output=True,
                                text=True, env=env, check=True).stdout)
    assert len(outs) == 1
    assert str(m.stable_hash("w:cat")) in outs.pop()


def test_overlap_similarity_order(load):
    m = load("ex05_hashed_embeddings")
    E = m.embed_many(["the engineer repairs the laptop", "an engineer repaired my laptops",
                      "stock prices fell sharply today"], 256)
    s = E @ E[0]
    assert s[0] == pytest.approx(1.0) and s[1] > s[2]
    assert m.embed_many([], 8).shape == (0, 8)


def test_collision_rate_matches_random_expectation(load):
    m = load("ex05_hashed_embeddings")
    words = [f"word{i}" for i in range(200)]
    for dim in (256, 1024):
        assert abs(m.collision_rate(words, dim) - m.expected_collision_rate(200, dim)) < 0.1
    assert m.collision_rate([], 8) == 0.0
    assert m.collision_rate(["a", "b"], 1) == 1.0


def test_vocab_vectors_rung(load):
    m = load("ex05_hashed_embeddings")
    vocab, X = m.vocab_vectors(["a b", "b c", ""])
    assert list(vocab) == ["a", "b", "c"]
    assert np.allclose(np.linalg.norm(X[:2], axis=1), 1) and np.all(X[2] == 0)
