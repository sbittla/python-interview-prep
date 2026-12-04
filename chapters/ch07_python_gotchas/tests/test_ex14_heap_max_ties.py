import heapq
import random

import pytest


@pytest.mark.parametrize("nums, k, expected", [
    ([5, 1, 9, 3, 7], 2, [9, 7]),
    ([5, 1, 9, 3, 7], 0, []),
    ([5, 1], 5, [5, 1]),                  # k larger than the input
    ([], 3, []),
    ([4, 4, 4, 1], 2, [4, 4]),
    ([-3, -1, -2], 1, [-1]),
])
def test_top_k_largest(load, nums, k, expected):
    assert load("ex14_heap_max_ties").top_k_largest(nums, k) == expected


def test_top_k_matches_nlargest(load):
    m = load("ex14_heap_max_ties")
    rng = random.Random(14)
    for _ in range(200):
        xs = [rng.randint(-50, 50) for _ in range(rng.randint(0, 30))]
        k = rng.randint(0, 10)
        assert m.top_k_largest(xs, k) == heapq.nlargest(k, xs)


def test_run_jobs_fifo_ties_and_no_payload_compare(load):
    m = load("ex14_heap_max_ties")
    jobs = [(2, {"name": "b"}), (1, {"name": "a"}), (2, {"name": "c"}), (0, {"name": "z"})]
    assert m.run_jobs(jobs) == ["z", "a", "b", "c"]
    assert m.run_jobs([]) == []
    same = [(1, {"name": n}) for n in "dcba"]
    assert m.run_jobs(same) == list("dcba")


def test_buggy_versions(load):
    m = load("ex14_heap_max_ties")
    assert m.buggy_top_k_largest([5, 1, 9], 2) == [1, 5]
    with pytest.raises(TypeError):
        m.buggy_run_jobs([(1, {"name": "a"}), (1, {"name": "b"})])
