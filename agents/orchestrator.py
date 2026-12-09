"""Runs the roster: the supervisor routes a question to one agent, which answers with the shared tools in our own
loop (the SDK's tool runner).

Cost controls (DECISIONS.md 2026-12-07/08):
- Prompt caching: tools and the agent's system prompt are frozen and come first, with a cache breakpoint on the
  system prompt; the plant clock and the question go in the user turn, after it. Automatic caching moves a second
  breakpoint along the conversation so each loop iteration reads the previous one from cache.
- Every model call is checked against and charged to a daily budget in `shared.llm_budget`: $2 per user per day
  for chat, $3 per day for unattended plant agents. Ledger jobs are `chat:<user>:<UTC date>` and
  `plant:<UTC date>` (wall-clock date: the budget is real money, not plant time).
- A `task_budget` per run lets the model pace itself; `MAX_ITERATIONS` caps the loop.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import anthropic

from agents.roster import DEFAULT_AGENT, ROSTER, ROUTER_SYSTEM, AgentSpec
from agents.tools import core, registry
from shared.llm_budget import PRICES, Budget, BudgetExceeded
from shared.schema import NodeType

MODEL = "claude-opus-5-5"
MAX_ITERATIONS = 14
MAX_TOKENS = 16000
TASK_BUDGET_TOKENS = 120_000
CHAT_CAP_USD = 2.0
PLANT_CAP_USD = 3.0
CALL_ESTIMATE_USD = 0.15      # checked before each model call; one loop step rarely costs more
BETAS = ["server-side-fallback-2026-07-01", "task-budgets-2026-03-13"]


def chat_budget(user_id: str, conn=None) -> Budget:
    """With `conn`, the ledger is the database (shared by every API process)."""
    return Budget(f"chat:{user_id}:{datetime.now(timezone.utc):%Y-%m-%d}", CHAT_CAP_USD, conn=conn)


def plant_budget(conn=None) -> Budget:
    return Budget(f"plant:{datetime.now(timezone.utc):%Y-%m-%d}", PLANT_CAP_USD, conn=conn)


@dataclass
class AgentResult:
    text: str
    agent: str
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    usage: dict[str, int] = field(default_factory=dict)
    cost_usd: float = 0.0
    stop_reason: str | None = None
    routed: bool = False


def _charge(budget: Budget, msg: Any, note: str) -> float:
    # A server-side fallback may answer on another model; price it at our model's rates if the ledger lacks it.
    model = msg.model if msg.model in PRICES else MODEL
    return budget.charge(model, msg.usage, note=f"{note} ({msg.model})" if model != msg.model else note)


def route(client: anthropic.Anthropic, question: str, budget: Budget) -> str:
    """The supervisor's routing step: one short, low-effort call that names the agent."""
    budget.check(0.02)
    msg = client.beta.messages.create(
        model=MODEL, max_tokens=1000, system=ROUTER_SYSTEM,
        messages=[{"role": "user", "content": question}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": {
            "type": "object", "properties": {"agent": {"type": "string", "enum": sorted(ROSTER)}},
            "required": ["agent"], "additionalProperties": False}}},
        betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    _charge(budget, msg, "route")
    if msg.stop_reason == "refusal":
        return DEFAULT_AGENT
    text = "".join(b.text for b in msg.content if b.type == "text")
    try:
        name = json.loads(text)["agent"]
    except (ValueError, KeyError, TypeError):
        return DEFAULT_AGENT
    return name if name in ROSTER else DEFAULT_AGENT


def clock_note(ctx: core.ToolContext) -> str:
    plants = sorted(n.id for n in ctx.view.find_nodes(NodeType.PLANT))
    return f"[Plant clock: {ctx.reader.now():%Y-%m-%d %H:%M} UTC. Plants: {', '.join(plants)}]"


def run(ctx: core.ToolContext, question: str, *, history: list[dict[str, Any]] | None = None,
        agent: str | None = None, budget: Budget, requested_by: str | None = None,
        client: anthropic.Anthropic | None = None) -> AgentResult:
    """Answer one question. `agent` picks a roster agent; None lets the supervisor route. `history` holds earlier
    turns of this chat (role/content dicts). `requested_by` (e.g. user:<id>) is stamped on proposals."""
    client = client or anthropic.Anthropic()
    spent0 = budget.spent()
    routed = agent is None
    name = route(client, question, budget) if routed else agent
    if name not in ROSTER:
        raise ValueError(f"unknown agent {name!r}; roster: {sorted(ROSTER)}")
    spec: AgentSpec = ROSTER[name]
    log: list[dict[str, Any]] = []
    messages = list(history or []) + [{"role": "user", "content": f"{clock_note(ctx)}\n\n{question}"}]
    budget.check(CALL_ESTIMATE_USD)
    runner = client.beta.messages.tool_runner(
        model=MODEL, max_tokens=MAX_TOKENS, max_iterations=MAX_ITERATIONS,
        system=[{"type": "text", "text": spec.system, "cache_control": {"type": "ephemeral"}}],
        tools=registry.build(spec.tools, ctx, log, agent=name, requested_by=requested_by),
        messages=messages, cache_control={"type": "ephemeral"},
        output_config={"effort": spec.effort, "task_budget": {"type": "tokens", "total": TASK_BUDGET_TOKENS}},
        betas=BETAS, fallbacks="default")
    usage = dict.fromkeys(("input_tokens", "output_tokens", "cache_read_input_tokens",
                           "cache_creation_input_tokens"), 0)
    final, over_budget = None, False
    for final in runner:                     # one message per model call
        for k in usage:
            usage[k] += getattr(final.usage, k, 0) or 0
        _charge(budget, final, f"{name}")
        if final.stop_reason == "tool_use":
            try:
                budget.check(CALL_ESTIMATE_USD)
            except BudgetExceeded:
                over_budget = True
                runner.close()
                break
    cost = round(budget.spent() - spent0, 6)
    if final is None:
        return AgentResult("(no answer)", name, log, usage, cost, None, routed)
    if final.stop_reason == "refusal":
        return AgentResult("I can't help with that request.", name, log, usage, cost, "refusal", routed)
    text = "\n".join(b.text for b in final.content if b.type == "text").strip()
    if over_budget:
        text = (text + "\n\n" if text else "") + ("(Stopped: today's agent budget is used up. The answer may be "
                                                  "incomplete.)")
        return AgentResult(text, name, log, usage, cost, "budget", routed)
    return AgentResult(text or "(no answer)", name, log, usage, cost, final.stop_reason, routed)
