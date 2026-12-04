import random

import pytest

NAME = "ex077_recover_bst"


def test_examples(load):
    m = load(NAME)
    assert m.repaired([1, 3, None, None, 2]) == [3, 1, None, None, 2]
    assert m.repaired([3, 1, 4, None, None, 2]) == [2, 1, 4, None, None, 3]


@pytest.mark.parametrize("values, expected", [
    ([1, 2], [2, 1]),                                       # root swapped with its left child
    ([2, None, 1], [1, None, 2]),
    ([4, 2, 6, 1, 7, 5, 3], [4, 2, 6, 1, 3, 5, 7]),         # far apart: two drops
])
def test_edge_cases(load, values, expected):
    m = load(NAME)
    for fn in (m.solve, m.minimal, m.stack_version, m.brute_force):
        assert m.repaired(values, fn) == expected


def _random_bst(m, rng, n):
    keys = rng.sample(range(100), n)
    root = None
    for k in keys:
        node = m.TreeNode(k)
        if root is None:
            root = node
            continue
        cur = root
        while True:
            side = "left" if k < cur.val else "right"
            if getattr(cur, side) is None:
                setattr(cur, side, node)
                break
            cur = getattr(cur, side)
    return root


def _all_nodes(root):
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        out.append(node)
        stack += [c for c in (node.left, node.right) if c]
    return out


def test_random_swaps(load):
    m = load(NAME)
    rng = random.Random(77)
    for _ in range(500):
        root = _random_bst(m, rng, rng.randint(2, 20))
        good = m.to_level(root)
        nodes = _all_nodes(root)
        a, b = rng.sample(nodes, 2)
        a.val, b.val = b.val, a.val
        broken = m.to_level(root)
        for fn in (m.solve, m.minimal, m.stack_version, m.brute_force):
            assert m.repaired(broken, fn) == good
