import json

import pytest

Q = "Order for ana@example.com arrived broken, refund please"


def make(m, *, flaky=0, sleep=None, policy=None, **kw):
    db = m.OrderDB(flaky_calls=flaky)
    slept = []
    agent = m.SupportAgent(policy or m.SupportPolicy(), m.build_tools(db),
                           sleep=sleep or slept.append, **kw)
    return agent, db, slept


def test_examples(load):
    m = load("ex12_mini_agent")
    agent = m.SupportAgent(m.SupportPolicy(), m.build_tools(m.OrderDB()), sleep=lambda s: None)
    assert agent.run(Q).answer["refunded_cents"] == 2599


def test_happy_path_with_transient_failures(load):
    m = load("ex12_mini_agent")
    agent, db, slept = make(m, flaky=2)
    res = agent.run(Q)
    assert res.stop_reason == "final" and res.answer["status"] == "refunded"
    assert slept == [0.5, 1.0] and res.slept == [0.5, 1.0]   # injected sleep, no real waiting
    assert db.refunds == {"A-1001": 2599}
    assert m.validate(res.answer, m.FINAL_SCHEMA) == []


def test_transient_failures_exhaust_retries(load):
    m = load("ex12_mini_agent")
    agent, db, slept = make(m, flaky=10, max_steps=3)
    res = agent.run(Q)
    assert res.stop_reason == "max_steps" and db.refunds == {}
    assert len(slept) == 6                       # 2 sleeps per tool use x 3 steps


def test_approval_guard(load):
    m = load("ex12_mini_agent")
    asked = []
    agent, db, _ = make(m, approve=lambda oid, cents: asked.append((oid, cents)) or False)
    res = agent.run("Refund A-1002 for ana@example.com")
    assert res.answer["status"] == "escalated" and db.refunds == {} and asked == [("A-1002", 12000)]
    agent, db, _ = make(m, approve=lambda oid, cents: True)
    assert agent.run("Refund A-1002 for ana@example.com").answer["refunded_cents"] == 12000
    agent, db, _ = make(m, approve=lambda oid, cents: pytest.fail("not needed below the limit"))
    assert agent.run(Q).answer["status"] == "refunded"


def test_refund_is_idempotent_across_turns(load):
    m = load("ex12_mini_agent")
    agent, db, _ = make(m)
    agent.run(Q)
    res = agent.run("Refund A-1001 for ana@example.com again")
    assert res.answer["status"] == "escalated" and "already refunded" in res.answer["message"]
    assert db.refunds == {"A-1001": 2599}


def test_invalid_final_answer_is_repaired(load):
    m = load("ex12_mini_agent")
    agent, _, _ = make(m, policy=m.SupportPolicy(sloppy_final=True))
    res = agent.run(Q)
    assert res.stop_reason == "final" and res.steps == 5
    feedback = [x["content"] for x in res.messages if x["role"] == "user"][-1]
    assert "missing required property 'refunded_cents'" in feedback


class Scripted:
    def __init__(self, replies):
        self.replies, self.n = replies, 0

    def complete(self, messages):
        self.n += 1
        return self.replies[min(self.n, len(self.replies)) - 1]


def test_malformed_unknown_and_invalid_calls_become_observations(load):
    m = load("ex12_mini_agent")
    final = json.dumps({"type": "final", "content": json.dumps(
        {"status": "no_action", "order_id": None, "refunded_cents": 0, "message": "ok"})})
    llm = Scripted(['{"type": "tool_call", "name": ',
                    '{"type": "tool_call", "id": "a", "name": "wire_money", "arguments": {}}',
                    '{"type": "tool_call", "id": "b", "name": "refund", "arguments": {"order_id": "A-1001", "amount_cents": "5"}}',
                    final])
    agent, db, slept = make(m, policy=llm)
    res = agent.run("hi")
    obs = [json.loads(x["content"]) for x in res.messages if x["role"] == "tool"]
    assert [o["error"]["type"] for o in obs] == ["invalid_input", "invalid_input"]
    assert "unknown tool" in obs[0]["error"]["message"] and "amount_cents" in obs[1]["error"]["message"]
    assert obs[0]["error"]["attempts"] == 0 and db.refunds == {} and slept == []
    assert res.stop_reason == "final" and res.steps == 4


def test_step_limit(load):
    m = load("ex12_mini_agent")
    agent, db, _ = make(m, max_steps=2)
    res = agent.run(Q)
    assert (res.stop_reason, res.steps, res.answer, db.refunds) == ("max_steps", 2, None, {})
    loop = Scripted(['{"type": "tool_call", "id": "x", "name": "find_orders", "arguments": {"email": "a@b.c"}}'])
    agent, _, _ = make(m, policy=loop, max_steps=4)
    assert agent.run("?").stop_reason == "max_steps" and loop.n == 4


def test_context_budget_and_overflow(load):
    m = load("ex12_mini_agent")
    policy = m.SupportPolicy()
    agent, _, _ = make(m, policy=policy, context_budget=300)
    for q in [Q, "Refund A-1001 for ana@example.com again", "Refund for zed@example.com please"]:
        agent.run(q)
    assert m.total_tokens(agent.messages) > 300 and max(policy.prompt_tokens) <= 300
    agent, _, _ = make(m, context_budget=120)
    res = agent.run(Q)
    assert res.stop_reason == "context_overflow" and res.answer is None


def test_no_orders(load):
    m = load("ex12_mini_agent")
    agent, _, _ = make(m)
    res = agent.run("Refund for zed@example.com please")
    assert res.answer == {"status": "no_action", "order_id": None, "refunded_cents": 0,
                          "message": "I found no orders for that address."}
