import random

import pytest

NAME = "ex089_use_every_ticket"


def test_examples(load):
    m = load(NAME)
    tickets = [("MUC", "LHR"), ("JFK", "MUC"), ("SFO", "SJC"), ("LHR", "SFO")]
    assert m.solve(tickets, "JFK") == ["JFK", "MUC", "LHR", "SFO", "SJC"]
    assert m.solve([("A", "B"), ("A", "C"), ("C", "A")], "A") == ["A", "C", "A", "B"]
    assert m.solve([], "X") == ["X"]


@pytest.mark.parametrize(
    "tickets, start, expected",
    [
        ([("A", "B"), ("A", "B"), ("B", "A")], "A", ["A", "B", "A", "B"]),
        ([("JFK", "SFO"), ("JFK", "ATL"), ("SFO", "ATL"), ("ATL", "JFK"), ("ATL", "SFO")], "JFK",
         ["JFK", "ATL", "JFK", "SFO", "ATL", "SFO"]),
        ([("A", "A")], "A", ["A", "A"]),
    ],
)
def test_edge_cases(load, tickets, start, expected):
    m = load(NAME)
    assert m.solve(tickets, start) == expected
    assert m.minimal(tickets, start) == expected


def test_long_chain(load):
    m = load(NAME)
    chain = [(f"P{i:06d}", f"P{i + 1:06d}") for i in range(100_000)]
    trip = m.solve(chain[::-1], "P000000")
    assert len(trip) == 100_001 and trip[-1] == "P100000"


def test_random_matches_brute_force(load):
    m = load(NAME)
    rng = random.Random(89)
    for _ in range(200):
        airports = "ABCD"[: rng.randint(1, 4)]
        start = rng.choice(airports)
        here, tickets = start, []
        for _ in range(rng.randint(0, 6)):
            nxt = rng.choice(airports)
            tickets.append((here, nxt))
            here = nxt
        rng.shuffle(tickets)
        expected = m.brute_force(tickets, start)
        assert m.solve(tickets, start) == expected
        assert m.minimal(tickets, start) == expected
