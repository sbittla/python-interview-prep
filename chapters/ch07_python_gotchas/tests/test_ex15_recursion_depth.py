import sys

import pytest


@pytest.mark.parametrize("n", [0, 1, 2, 500])
def test_small_chains(load, n):
    m = load("ex15_recursion_depth")
    assert m.chain_length(m.build_chain(n)) == n


def test_deeper_than_recursion_limit(load):
    m = load("ex15_recursion_depth")
    n = sys.getrecursionlimit() * 10
    assert m.chain_length(m.build_chain(n)) == n


def test_buggy_hits_recursion_limit(load):
    m = load("ex15_recursion_depth")
    assert m.buggy_chain_length(m.build_chain(100)) == 100
    with pytest.raises(RecursionError):
        m.buggy_chain_length(m.build_chain(sys.getrecursionlimit() * 10))
