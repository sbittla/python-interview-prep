import random

import pytest

NAME = "ex135_transit_travel_times"


def model_run(ops, args):
    """Reference: keep every finished trip and average with exact fractions."""
    from fractions import Fraction
    open_trips, trips, out = {}, [], [None]
    for op, a in zip(ops[1:], args[1:]):
        if op == "check_in":
            open_trips[a[0]] = (a[1], a[2])
            out.append(None)
        elif op == "check_out":
            s, t0 = open_trips.pop(a[0])
            trips.append((s, a[1], a[2] - t0))
            out.append(None)
        else:
            d = [x for s, e, x in trips if (s, e) == (a[0], a[1])]
            out.append(round(float(Fraction(sum(d), len(d))), 5) if d else -1.0)
    return out


def test_examples(load):
    m = load(NAME)
    ops = ["TransitTimes", "check_in", "check_out", "check_in", "check_out", "average", "average"]
    args = [[], [1, "A", 3], [1, "B", 8], [2, "A", 10], [2, "B", 22], ["A", "B"], ["B", "A"]]
    assert m.solve(ops, args) == [None, None, None, None, None, 8.5, -1.0]


@pytest.mark.parametrize("fn", ["solve", "minimal", "brute_force"])
def test_round_trip_and_same_station(load, fn):
    m = load(NAME)
    ops = ["TransitTimes", "check_in", "check_out", "check_in", "check_out", "average", "average"]
    args = [[], [5, "X", 0], [5, "X", 4], [5, "X", 10], [5, "Y", 13], ["X", "X"], ["X", "Y"]]
    assert getattr(m, fn)(ops, args) == [None] * 5 + [4.0, 3.0]


def test_random_against_model(load):
    m = load(NAME)
    rng = random.Random(135)
    stations = ["A", "B", "C"]
    for _ in range(300):
        ops, args, t, inside = ["TransitTimes"], [[]], 0, {}
        for _ in range(rng.randint(0, 40)):
            t += rng.randint(0, 5)
            card = rng.randint(1, 4)
            choice = rng.random()
            if choice < 0.3:
                ops.append("average")
                args.append([rng.choice(stations), rng.choice(stations)])
            elif card in inside:
                ops.append("check_out")
                args.append([card, rng.choice(stations), t])
                del inside[card]
            else:
                ops.append("check_in")
                args.append([card, rng.choice(stations), t])
                inside[card] = True
        expected = model_run(ops, args)
        assert m.solve(ops, args) == expected
        assert m.minimal(ops, args) == expected
        assert m.brute_force(ops, args) == expected
