import random

import pytest

CLASSES = ["HitCounterBrute", "HitCounterDeque", "HitCounterBuckets", "HitCounterQueue"]


@pytest.fixture
def m(load):
    return load("ex05_hit_counter")


@pytest.mark.parametrize("name", CLASSES)
def test_docstring(m, name):
    hc = getattr(m, name)()
    for t in (1, 2, 3):
        hc.hit(t)
    assert (hc.get_hits(4), hc.get_hits(300), hc.get_hits(301), hc.get_hits(302)) == (3, 3, 2, 1)


@pytest.mark.parametrize("name", CLASSES)
def test_empty_and_window_edges(m, name):
    hc = getattr(m, name)(window=10)
    assert hc.get_hits(5) == 0
    hc.hit(5)
    hc.hit(5)
    assert hc.get_hits(14) == 2 and hc.get_hits(15) == 0


@pytest.mark.parametrize("name", CLASSES)
def test_long_gap_reuses_slots(m, name):
    hc = getattr(m, name)(window=5)
    hc.hit(3)
    hc.hit(8)                      # same slot as 3 in the ring version
    hc.hit(1_000_000_003)
    assert hc.get_hits(1_000_000_003) == 1


@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("name", CLASSES[1:])
def test_random_stream_matches_brute(m, name, seed):
    rng = random.Random(seed)
    window = rng.choice([1, 3, 10, 300])
    ref, hc = m.HitCounterBrute(window), getattr(m, name)(window)
    t = rng.randint(1, 5)
    for _ in range(600):
        t += rng.choice([0, 0, 0, 1, 1, 2, window // 2 + 1, 3 * window])
        if rng.random() < 0.7:
            for _ in range(rng.randint(1, 4)):
                ref.hit(t)
                hc.hit(t)
        else:
            assert hc.get_hits(t) == ref.get_hits(t)


def test_bucket_memory_is_fixed(m):
    hc = m.HitCounterBuckets(window=60)
    for _ in range(10_000):
        hc.hit(10)
    assert len(hc.counts) == len(hc.times) == 60 and hc.get_hits(69) == 10_000
