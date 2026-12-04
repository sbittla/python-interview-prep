import pytest

T = list("abcdefgh")
CHAT = [
    ("system", "You are a concise assistant for a bike shop."),
    ("user", "Do you sell helmets?"),
    ("assistant", "Yes, we stock road and mountain helmets in three sizes."),
    ("user", "What sizes exactly, and what do they cost?"),
    ("assistant", "Small, medium and large; all cost 59 euros."),
    ("user", "Can I return one if it does not fit?"),
]


@pytest.mark.parametrize("strategy, budget, expected", [
    ("head", 3, list("abc")), ("tail", 3, list("fgh")),
    ("middle", 5, ["a", "b", "…", "g", "h"]), ("middle", 4, ["a", "b", "…", "h"]),
    ("middle", 2, ["a", "…"]), ("middle", 1, ["…"]),
    ("head", 0, []), ("tail", 0, []), ("middle", 0, []),
    ("head", 8, T), ("tail", 8, T), ("middle", 8, T), ("middle", 20, T),
])
def test_truncate(load, strategy, budget, expected):
    m = load("ex04_token_budget")
    out = m.truncate(T, budget, strategy)
    assert out == expected
    assert len(out) <= budget


def test_truncate_errors_and_no_alias(load):
    m = load("ex04_token_budget")
    with pytest.raises(ValueError):
        m.truncate(T, -1)
    with pytest.raises(ValueError):
        m.truncate(T, 3, "random")
    out = m.truncate(T, 10)
    assert out == T and out is not T
    assert m.truncate([], 0, "middle") == []


def test_fit_messages_windows(load):
    m = load("ex04_token_budget")
    roles = lambda kept: [CHAT.index(x) for x in kept]
    assert roles(m.fit_messages(CHAT, 120, 16)) == [0, 1, 2, 3, 4, 5]
    assert roles(m.fit_messages(CHAT, 60, 16)) == [0, 4, 5]
    assert roles(m.fit_messages(CHAT, 45, 16)) == [0, 5]
    for w in range(0, 140):
        try:
            kept = m.fit_messages(CHAT, w, 16)
        except ValueError:
            continue
        assert sum(m.message_cost(t) for _, t in kept) <= w - 16


def test_fit_messages_contiguous_no_hole(load):
    m = load("ex04_token_budget")
    chat = [("system", "s"), ("user", "a"), ("assistant", " ".join(["x"] * 50)), ("user", "b")]
    kept = m.fit_messages(chat, 30, 0)                        # big middle turn does not fit
    assert kept == [chat[0], chat[3]]                         # older "a" must NOT be kept


def test_fit_messages_errors(load):
    m = load("ex04_token_budget")
    with pytest.raises(ValueError):
        m.fit_messages(CHAT, 40, 16)                          # system + latest too big
    with pytest.raises(ValueError):
        m.fit_messages(CHAT[:1], 20, 16)                      # system alone too big
    with pytest.raises(ValueError):
        m.fit_messages(CHAT, 100, 100)                        # reserve eats the window
    assert m.fit_messages([], 10, 0) == []
    assert m.fit_messages(CHAT[1:], 100, 0) == CHAT[1:]       # no system message


def test_naive_rung_agrees(load):
    m = load("ex04_token_budget")

    def outcome(fn, w):
        try:
            return fn(CHAT, w, 16)
        except ValueError:
            return "err"
    assert all(outcome(m.fit_messages, w) == outcome(m.fit_messages_naive, w) for w in range(140))
