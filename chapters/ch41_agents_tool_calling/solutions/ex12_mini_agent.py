"""
Exercise 12 — A Mini Support Agent, End to End                       [Tier: ★ Core]
Chapter 41 · Pattern: composition of the chapter's parts · Target time: 45 min

Problem
-------
Build ``SupportAgent`` that answers refund requests by combining the earlier exercises:

- tools registered with schemas and validated before every call (Exercise 02);
- transient tool failures retried with exponential backoff and an **injected** ``sleep``;
  other failures returned to the model as observations (Exercise 05);
- the conversation persists across ``run`` calls (multi-turn) and the prompt is trimmed to
  ``context_budget`` tokens before every model call (Exercise 07); if even the newest exchange
  does not fit, stop with ``"context_overflow"`` instead of crashing;
- the final answer is a JSON object validated against ``FINAL_SCHEMA``; an invalid one gets
  one corrective message per attempt (Exercise 06);
- a step limit: at most ``max_steps`` model calls per ``run`` (Exercise 03), stop reasons
  ``"final"``, ``"max_steps"`` or ``"context_overflow"``;
- a side-effect guard: ``refund`` above ``approval_limit_cents`` runs only if the injected
  ``approve(order_id, amount_cents) -> bool`` says yes; refunds happen at most once per order (a
  duplicate refund is refused, never paid twice).

``agent.run(question)`` returns ``AgentResult(answer: dict | None, stop_reason, steps,
messages, slept)``; ``messages`` is the whole conversation in Exercise 03's format, so
Exercise 11 can score it.

Examples
--------
>>> agent = SupportAgent(SupportPolicy(), build_tools(OrderDB()), sleep=lambda s: None)
>>> agent.run("Order for ana@example.com arrived broken, refund please").answer["refunded_cents"]
2599

Constraints
-----------
- Standard library only, no network, deterministic; the model is a rule-based mock policy.

Approach ladder
---------------
1. Brute force — a script that calls the tools in a fixed order: no model, no recovery.
2. Improved   — Exercise 03's loop as is: no retries, unbounded context, free-text answers,
   and a refund tool any model reply can trigger.
3. Optimal    — the loop plus the guards above. Cost per run: <= max_steps model calls, each
   prompt <= context_budget tokens, <= max_attempts calls per tool use.

Hints
-----
- Keep each concern in one small function (dispatch, observe, finalise); the loop just
  sequences them.
- Put ``"tool_calls"`` on assistant messages that call tools so trimming can summarise them.

Follow-ups
----------
- Where would you log for observability? One structured event per model call and tool call,
  with a run id (→ §43.5).
- Corrective ``user`` messages start a new exchange, so trimming can drop the question they
  refer to; tag them so they stay with their exchange.
- What changes if the policy is a real LLM? Nothing in the loop: that is the point of testing
  against a mock first.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Callable

from ex01_mock_llm import Final, ModelOutputError, parse_model_output
from ex02_tool_schema import ToolError, ToolRegistry
from ex05_tool_errors_retries import ToolOutcome, TransientToolError, execute_with_retries, to_observation
from ex06_structured_output import extract_json, validate
from ex07_conversation_memory import total_tokens, trim_history

FINAL_SCHEMA = {
    "type": "object",
    "properties": {"status": {"type": "string", "enum": ["refunded", "escalated", "no_action"]},
                   "order_id": {"type": ["string", "null"]},
                   "refunded_cents": {"type": "integer", "minimum": 0},
                   "message": {"type": "string", "minLength": 1}},
    "required": ["status", "order_id", "refunded_cents", "message"],
    "additionalProperties": False,
}


class OrderDB:
    def __init__(self, flaky_calls: int = 0) -> None:
        self.orders = {"A-1001": {"email": "ana@example.com", "total_cents": 2599, "status": "delivered"},
                       "A-1002": {"email": "ana@example.com", "total_cents": 12000, "status": "delivered"},
                       "B-2001": {"email": "bo@example.com", "total_cents": 900, "status": "shipped"}}
        self.flaky_calls, self.refunds = flaky_calls, {}

    def maybe_fail(self) -> None:
        if self.flaky_calls > 0:
            self.flaky_calls -= 1
            raise TransientToolError("503 order service unavailable")


def build_tools(db: OrderDB) -> ToolRegistry:
    reg = ToolRegistry()

    @reg.register
    def find_orders(email: str) -> list:
        """List a customer's orders, newest first.

        Args:
            email: Customer e-mail address.
        """
        db.maybe_fail()
        return sorted((oid for oid, o in db.orders.items() if o["email"] == email), reverse=True)

    @reg.register
    def get_order(order_id: str) -> dict:
        """Get one order.

        Args:
            order_id: Order id such as A-1001.
        """
        if order_id not in db.orders:
            raise KeyError(f"no order {order_id!r}")
        return {"order_id": order_id, **db.orders[order_id]}

    @reg.register
    def refund(order_id: str, amount_cents: int) -> dict:
        """Refund an order (side effect).

        Args:
            order_id: Order to refund.
            amount_cents: Amount in cents, at most the order total.
        """
        order = db.orders[order_id]
        if order_id in db.refunds:
            raise ValueError(f"order {order_id} was already refunded")
        if not 0 < amount_cents <= order["total_cents"]:
            raise ValueError(f"amount must be in 1..{order['total_cents']}")
        db.refunds[order_id] = amount_cents
        return {"order_id": order_id, "refunded_cents": amount_cents}

    return reg


@dataclass
class AgentResult:
    answer: dict | None
    stop_reason: str
    steps: int
    messages: list[dict]
    slept: list[float] = field(default_factory=list)


class SupportAgent:
    def __init__(self, llm, tools: ToolRegistry, *, sleep: Callable[[float], None],
                 approve: Callable[[str, int], bool] = lambda oid, cents: False,
                 approval_limit_cents: int = 5_000, max_steps: int = 8, context_budget: int = 400) -> None:
        self.llm, self.tools, self.approve = llm, tools, approve
        self.approval_limit, self.max_steps, self.budget = approval_limit_cents, max_steps, context_budget
        self.slept: list[float] = []
        self.messages = [{"role": "system", "content": "You are a refund assistant. Tools: "
                          + ", ".join(tools.names()) + ". Final answer: JSON per schema "
                          + json.dumps(FINAL_SCHEMA, sort_keys=True)}]
        self._sleep = lambda s: (self.slept.append(s), sleep(s))

    def dispatch(self, name: str, args: dict) -> ToolOutcome:
        try:
            self.tools.validate(name, args)
        except ToolError as exc:
            return ToolOutcome(False, None, "invalid_input", str(exc), 0)
        if name == "refund" and args["amount_cents"] > self.approval_limit \
                and not self.approve(args["order_id"], args["amount_cents"]):
            return ToolOutcome(False, None, "invalid_input", "refund above the approval limit was "
                               "not approved; escalate to a human", 0)
        return execute_with_retries(lambda **a: self.tools.call(name, a), args, sleep=self._sleep)

    def run(self, question: str) -> AgentResult:
        messages = self.messages
        messages.append({"role": "user", "content": question})
        for step in range(1, self.max_steps + 1):
            try:
                prompt, _ = trim_history(messages, self.budget)
            except ValueError:  # the newest exchange alone is too big
                return AgentResult(None, "context_overflow", step - 1, messages, self.slept)
            raw = self.llm.complete(prompt)
            try:
                out = parse_model_output(raw)
            except ModelOutputError as exc:
                messages += [{"role": "assistant", "content": raw},
                             {"role": "user", "content": f"Invalid reply ({exc}); reply with JSON."}]
                continue
            if isinstance(out, Final):
                messages.append({"role": "assistant", "content": raw})
                try:
                    answer = extract_json(out.content)
                    errors = validate(answer, FINAL_SCHEMA)
                except ValueError as exc:
                    errors = [f"$: {exc}"]
                if not errors:
                    return AgentResult(answer, "final", step, messages, self.slept)
                messages.append({"role": "user", "content": "Final answer invalid: " + "; ".join(errors)})
                continue
            messages.append({"role": "assistant", "content": raw, "tool_calls": [
                {"id": out.id, "name": out.name, "arguments": out.arguments}]})
            outcome = self.dispatch(out.name, out.arguments)
            messages.append({"role": "tool", "tool_call_id": out.id, "name": out.name,
                             "content": to_observation(outcome)})
        return AgentResult(None, "max_steps", self.max_steps, messages, self.slept)


class SupportPolicy:
    """Deterministic stand-in for the model. ``sloppy_final`` makes its first final answer
    miss a required field, to exercise the repair path."""

    def __init__(self, sloppy_final: bool = False) -> None:
        self.sloppy_final, self.calls, self.prompt_tokens = sloppy_final, 0, []

    def complete(self, messages: list[dict]) -> str:
        self.calls += 1
        self.prompt_tokens.append(total_tokens(messages))
        start = max(i for i, m in enumerate(messages) if m["role"] == "user"
                    and not m["content"].startswith(("Invalid reply", "Final answer invalid")))
        question = messages[start]["content"]  # the latest real question
        obs = [(m["name"], json.loads(m["content"])) for m in messages[start:] if m["role"] == "tool"]

        def call(name: str, **args) -> str:
            return json.dumps({"type": "tool_call", "id": f"call_{self.calls}", "name": name, "arguments": args})

        def final(status: str, order_id, cents: int, message: str) -> str:
            body = {"status": status, "order_id": order_id, "refunded_cents": cents, "message": message}
            if self.sloppy_final and not any("Final answer invalid" in m["content"] for m in messages):
                body.pop("refunded_cents")
            return json.dumps({"type": "final", "content": json.dumps(body)})

        if not obs or (obs[-1][0] == "find_orders" and not obs[-1][1]["ok"]):
            email = re.search(r"[\w.]+@[\w.]+\w", question)
            return call("find_orders", email=email.group(0) if email else "")
        name, last = obs[-1]
        if name == "find_orders":
            ids = last["result"]
            wanted = re.search(r"[A-Z]-\d{4}", question)
            if not ids:
                return final("no_action", None, 0, "I found no orders for that address.")
            return call("get_order", order_id=wanted.group(0) if wanted else ids[-1])
        if name == "get_order" and last["ok"]:
            o = last["result"]
            return call("refund", order_id=o["order_id"], amount_cents=o["total_cents"])
        if name == "refund" and last["ok"]:
            r = last["result"]
            return final("refunded", r["order_id"], r["refunded_cents"], "Your refund is on its way.")
        oid = next((a["result"]["order_id"] for n, a in obs if n == "get_order" and a["ok"]), None)
        return final("escalated", oid, 0, "A colleague will review this: " + last["error"]["message"])


def main() -> None:
    scenarios = [
        ("small refund, flaky DB", "Order for ana@example.com arrived broken, refund please",
         dict(flaky=2), dict(), dict()),
        ("over limit, not approved", "Refund A-1002 for ana@example.com, it never worked",
         dict(), dict(), dict()),
        ("over limit, approved", "Refund A-1002 for ana@example.com, it never worked",
         dict(), dict(), dict(approve=lambda oid, cents: cents <= 15_000)),
        ("sloppy final answer", "Order for ana@example.com arrived broken, refund please",
         dict(), dict(sloppy_final=True), dict()),
        ("no orders", "Refund for zed@example.com please", dict(), dict(), dict()),
        ("tiny step limit", "Order for ana@example.com arrived broken, refund please",
         dict(), dict(), dict(max_steps=2)),
    ]
    for label, question, db_kw, pol_kw, agent_kw in scenarios:
        db, policy = OrderDB(flaky_calls=db_kw.get("flaky", 0)), SupportPolicy(**pol_kw)
        agent = SupportAgent(policy, build_tools(db), sleep=lambda s: None, **agent_kw)
        res = agent.run(question)
        tools = [m["name"] for m in res.messages if m["role"] == "tool"]
        print(f"== {label}: stop={res.stop_reason} steps={res.steps} slept={res.slept}")
        print(f"   tools={tools} refunds={db.refunds}")
        print(f"   answer={json.dumps(res.answer, sort_keys=True)}")

    print("== one conversation, three requests, context budget 300")
    db, policy = OrderDB(), SupportPolicy()
    agent = SupportAgent(policy, build_tools(db), sleep=lambda s: None, context_budget=300)
    for q in ["Order for ana@example.com arrived broken, refund please",
              "Refund A-1001 for ana@example.com again", "Refund for zed@example.com please"]:
        res = agent.run(q)
        print(f"   {q[:40]:40} -> {res.answer['status']:9} history={total_tokens(res.messages)} tokens")
    print(f"   refunds={db.refunds}; largest prompt sent: {max(policy.prompt_tokens)} tokens")
    res = SupportAgent(SupportPolicy(), build_tools(OrderDB()), sleep=lambda s: None,
                       context_budget=120).run("Order for ana@example.com arrived broken, refund please")
    print(f"   budget 120: stop={res.stop_reason} steps={res.steps}")


if __name__ == "__main__":
    main()
