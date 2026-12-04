import copy

import pytest


def test_examples(load):
    m = load("ex07_conversation_memory")
    assert m.count_tokens({"role": "user", "content": "hi there"}) == 6
    assert m.count_tokens({"role": "assistant", "content": "", "tool_calls": []}) == 4


def test_split_exchanges(load):
    m = load("ex07_conversation_memory")
    msgs = m.demo_conversation(3)
    system, exchanges = m.split_exchanges(msgs)
    assert system["role"] == "system" and len(exchanges) == 3
    assert all(ex[0]["role"] == "user" and len(ex) == 4 for ex in exchanges)
    assert m.split_exchanges([]) == (None, [])
    none_sys, ex = m.split_exchanges([{"role": "assistant", "content": "hello"},
                                      {"role": "user", "content": "q"}])
    assert none_sys is None and [len(e) for e in ex] == [1, 1]


def test_trim_within_budget_is_noop(load):
    m = load("ex07_conversation_memory")
    msgs = m.demo_conversation(2)
    kept, dropped = m.trim_history(msgs, 10_000)
    assert kept == msgs and dropped == 0


def test_trim_drops_oldest_exchanges_and_adds_summary(load):
    m = load("ex07_conversation_memory")
    msgs = m.demo_conversation(4)
    before = copy.deepcopy(msgs)
    kept, dropped = m.trim_history(msgs, 80)
    assert msgs == before                      # caller's list untouched
    assert dropped == 3 and m.total_tokens(kept) <= 80
    assert [x["role"] for x in kept] == ["system", "system", "user", "assistant", "tool", "assistant"]
    assert kept[1]["content"].startswith("Summary of 3 earlier exchange(s); tools used: get_weather x3")
    assert "Cairo" in kept[1]["content"] and "Lima" in kept[2]["content"]
    assert m.orphan_results(kept) == []


def test_summary_omitted_when_it_does_not_fit(load):
    m = load("ex07_conversation_memory")
    msgs = m.demo_conversation(4)
    kept, dropped = m.trim_history(msgs, 60)
    assert dropped == 3 and [x["role"] for x in kept][:2] == ["system", "user"]


def test_trim_never_breaks_tool_pairs(load):
    m = load("ex07_conversation_memory")
    msgs = m.demo_conversation(6)
    for budget in range(54, 300, 7):
        kept, _ = m.trim_history(msgs, budget)
        assert m.total_tokens(kept) <= budget
        assert m.orphan_results(kept) == []
        assert kept[0]["role"] == "system"
        assert next(x for x in kept if x["role"] != "system")["role"] == "user"


def test_pinned_part_over_budget_raises(load):
    m = load("ex07_conversation_memory")
    with pytest.raises(ValueError):
        m.trim_history(m.demo_conversation(2), 20)


def test_sliding_window_orphans_and_loses_system(load):
    m = load("ex07_conversation_memory")
    window = m.sliding_window(m.demo_conversation(4), 6)
    assert window[0]["role"] == "tool" and m.orphan_results(window) == ["c2"]
    assert m.sliding_window(m.demo_conversation(1), 0) == []


def test_summarize_counts_tools(load):
    m = load("ex07_conversation_memory")
    _, exchanges = m.split_exchanges(m.demo_conversation(2))
    s = m.summarize(exchanges)
    assert s["role"] == "system"
    assert "2 earlier exchange(s)" in s["content"] and "get_weather x2" in s["content"]
    assert "Lisbon" in s["content"]
    assert "tools used: none" in m.summarize([[{"role": "user", "content": "hi"}]])["content"]


def test_agent_memory_renders_sorted_facts(load):
    m = load("ex07_conversation_memory")
    mem = m.AgentMemory("Base.")
    assert mem.system_message() == {"role": "system", "content": "Base."}
    mem.remember("units", "celsius")
    mem.remember("home_city", "Oslo")
    mem.remember("units", "fahrenheit")
    assert mem.system_message()["content"] == "Base. Known facts: home_city=Oslo; units=fahrenheit."
