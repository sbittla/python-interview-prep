import random

NAME = "ex134_snapshot_array"


def model_run(ops, args):
    """Reference: a dict of full copies keyed by snapshot id."""
    arr = [0] * args[0][0]
    snaps = {}
    out = [None]
    for op, a in zip(ops[1:], args[1:]):
        if op == "set":
            arr[a[0]] = a[1]
            out.append(None)
        elif op == "snap":
            snaps[len(snaps)] = list(arr)
            out.append(len(snaps) - 1)
        else:
            out.append(snaps[a[1]][a[0]])
    return out


def test_examples(load):
    m = load(NAME)
    ops = ["SnapshotArray", "set", "snap", "set", "get", "snap", "get"]
    args = [[3], [0, 5], [], [0, 6], [0, 0], [], [0, 1]]
    assert m.solve(ops, args) == [None, None, 0, None, 5, 1, 6]


def test_unset_index_and_repeated_sets(load):
    m = load(NAME)
    ops = ["SnapshotArray", "snap", "snap", "set", "set", "snap", "get", "get", "get"]
    args = [[2], [], [], [1, 4], [1, 9], [], [1, 0], [1, 2], [0, 2]]
    expected = [None, 0, 1, None, None, 2, 0, 9, 0]
    assert m.solve(ops, args) == expected
    assert m.minimal(ops, args) == expected
    assert m.brute_force(ops, args) == expected


def test_many_snaps_are_cheap(load):
    m = load(NAME)
    arr = m.SnapshotArray(50_000)
    for _ in range(50_000):
        arr.snap()
    arr.set(3, 8)
    assert arr.get(3, 49_999) == 0
    assert arr.get(3, arr.snap()) == 8


def test_random_against_model(load):
    m = load(NAME)
    rng = random.Random(134)
    for _ in range(300):
        n = rng.randint(1, 4)
        ops, args, snaps = ["SnapshotArray"], [[n]], 0
        for _ in range(rng.randint(0, 40)):
            op = rng.choice(["set", "set", "snap", "get"])
            if op == "get" and snaps == 0:
                op = "snap"
            ops.append(op)
            if op == "set":
                args.append([rng.randrange(n), rng.randint(-3, 3)])
            elif op == "snap":
                args.append([])
                snaps += 1
            else:
                args.append([rng.randrange(n), rng.randrange(snaps)])
        expected = model_run(ops, args)
        assert m.solve(ops, args) == expected
        assert m.minimal(ops, args) == expected
        assert m.brute_force(ops, args) == expected
