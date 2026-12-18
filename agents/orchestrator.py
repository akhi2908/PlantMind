"""Runs the roster: the chief allocates a specialist (and a USD allotment), which answers with shared tools.

Cost controls (DECISIONS.md 2026-12-08 / 2026-12-18):
- Prompt caching: tools and the agent's system prompt are frozen and come first, with a cache breakpoint on the
  system prompt; the plant clock and the question go in the user turn, after it. Automatic caching moves a second
  breakpoint along the conversation so each loop iteration reads the previous one from cache.
- Every model call is checked against and charged to a daily budget in `shared.llm_budget`: $2 per user per day
  for chat, $3 per day for unattended plant agents. Ledger jobs are `chat:<user>:<UTC date>` and
  `plant:<UTC date>` (wall-clock date: the budget is real money, not plant time).
- The chief returns a per-run `allotment_usd`; the specialist stops when that allotment is spent.
- A `task_budget` per run lets the model pace itself; `MAX_ITERATIONS` caps the loop.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import anthropic

from agents.roster import ALLOCATOR_SYSTEM, DEFAULT_AGENT, ROSTER, AgentSpec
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
DEFAULT_ALLOTMENT_USD = 0.50
MIN_ALLOTMENT_USD = 0.10
BETAS = ["server-side-fallback-2026-07-01", "task-budgets-2026-03-13"]


def chat_budget(user_id: str, conn=None) -> Budget:
    """With `conn`, the ledger is the database (shared by every API process)."""
    return Budget(f"chat:{user_id}:{datetime.now(timezone.utc):%Y-%m-%d}", CHAT_CAP_USD, conn=conn)


def plant_budget(conn=None) -> Budget:
    return Budget(f"plant:{datetime.now(timezone.utc):%Y-%m-%d}", PLANT_CAP_USD, conn=conn)


@dataclass
class Allotment:
    agent: str
    allotment_usd: float
    reason: str
    answer_myself: bool = False


@dataclass
class AgentResult:
    text: str
    agent: str
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    usage: dict[str, int] = field(default_factory=dict)
    cost_usd: float = 0.0
    stop_reason: str | None = None
    routed: bool = False
    allotment_usd: float | None = None
    allotment_reason: str | None = None


def _charge(budget: Budget, msg: Any, note: str, *, agent: str | None = None,
            session_id: str | None = None) -> float:
    # A server-side fallback may answer on another model; price it at our model's rates if the ledger lacks it.
    model = msg.model if msg.model in PRICES else MODEL
    return budget.charge(model, msg.usage,
                         note=f"{note} ({msg.model})" if model != msg.model else note,
                         agent=agent, session_id=session_id)


def _clamp_allotment(requested: float, remaining: float) -> float:
    if remaining <= 0:
        return 0.0
    cap = min(remaining, DEFAULT_ALLOTMENT_USD * 2)
    return max(MIN_ALLOTMENT_USD, min(float(requested), cap, remaining))


def allocate(client: anthropic.Anthropic, question: str, budget: Budget, *,
             agent: str | None = None, session_id: str | None = None) -> Allotment:
    """Chief's routing + allotment step: one short, low-effort structured call."""
    remaining = max(0.0, budget.remaining())
    forced = agent if agent in ROSTER else None
    budget.check(0.02)
    user = (f"remaining_usd={remaining:.2f}\n"
            + (f"preferred_agent={forced}\n" if forced else "")
            + f"question:\n{question}")
    schema = {
        "type": "object",
        "properties": {
            "agent": {"type": "string", "enum": sorted(ROSTER)},
            "allotment_usd": {"type": "number"},
            "reason": {"type": "string"},
            "answer_myself": {"type": "boolean"},
        },
        "required": ["agent", "allotment_usd", "reason", "answer_myself"],
        "additionalProperties": False,
    }
    msg = client.beta.messages.create(
        model=MODEL, max_tokens=1000, system=ALLOCATOR_SYSTEM,
        messages=[{"role": "user", "content": user}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}},
        betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    _charge(budget, msg, "allocate", agent="chief", session_id=session_id)
    if msg.stop_reason == "refusal":
        name = forced or DEFAULT_AGENT
        return Allotment(name, _clamp_allotment(DEFAULT_ALLOTMENT_USD, budget.remaining()),
                         "refusal fallback", answer_myself=name == "chief")
    text = "".join(b.text for b in msg.content if b.type == "text")
    try:
        data = json.loads(text)
        name = data["agent"]
        answer_myself = bool(data.get("answer_myself"))
        reason = str(data.get("reason") or "")
        requested = float(data.get("allotment_usd") or DEFAULT_ALLOTMENT_USD)
    except (ValueError, KeyError, TypeError):
        name = forced or DEFAULT_AGENT
        return Allotment(name, _clamp_allotment(DEFAULT_ALLOTMENT_USD, budget.remaining()),
                         "parse fallback", answer_myself=name == "chief")
    if forced:
        name = forced
        answer_myself = forced == "chief"
    if name not in ROSTER:
        name = DEFAULT_AGENT
        answer_myself = True
    if answer_myself:
        name = "chief"
    return Allotment(name, _clamp_allotment(requested, budget.remaining()), reason or "allotted",
                     answer_myself=name == "chief" and answer_myself)


def route(client: anthropic.Anthropic, question: str, budget: Budget) -> str:
    """Back-compat: return only the agent name from an allotment call."""
    return allocate(client, question, budget).agent


def clock_note(ctx: core.ToolContext) -> str:
    plants = sorted(n.id for n in ctx.view.find_nodes(NodeType.PLANT))
    return f"[Plant clock: {ctx.reader.now():%Y-%m-%d %H:%M} UTC. Plants: {', '.join(plants)}]"


def _run_specialist(ctx: core.ToolContext, question: str, *, history: list[dict[str, Any]] | None,
                    spec: AgentSpec, budget: Budget, allotment_usd: float, requested_by: str | None,
                    client: anthropic.Anthropic, session_id: str | None) -> tuple[str, list, dict, str | None, bool]:
    """Tool loop for one agent. Stops on daily budget or allotment exhaustion. Returns text, log, usage, stop, over."""
    log: list[dict[str, Any]] = []
    messages = list(history or []) + [{"role": "user", "content": f"{clock_note(ctx)}\n\n{question}"}]
    budget.check(min(CALL_ESTIMATE_USD, allotment_usd))
    runner = client.beta.messages.tool_runner(
        model=MODEL, max_tokens=MAX_TOKENS, max_iterations=MAX_ITERATIONS,
        system=[{"type": "text", "text": spec.system, "cache_control": {"type": "ephemeral"}}],
        tools=registry.build(spec.tools, ctx, log, agent=spec.name, requested_by=requested_by),
        messages=messages, cache_control={"type": "ephemeral"},
        output_config={"effort": spec.effort, "task_budget": {"type": "tokens", "total": TASK_BUDGET_TOKENS}},
        betas=BETAS, fallbacks="default")
    usage = dict.fromkeys(("input_tokens", "output_tokens", "cache_read_input_tokens",
                           "cache_creation_input_tokens"), 0)
    spent_run = 0.0
    final, over_budget = None, False
    for final in runner:
        for k in usage:
            usage[k] += getattr(final.usage, k, 0) or 0
        spent_run += _charge(budget, final, f"{spec.name}", agent=spec.name, session_id=session_id)
        if final.stop_reason == "tool_use":
            try:
                if spent_run + CALL_ESTIMATE_USD > allotment_usd + 1e-9:
                    raise BudgetExceeded("allotment")
                budget.check(CALL_ESTIMATE_USD)
            except BudgetExceeded:
                over_budget = True
                runner.close()
                break
    if final is None:
        return "(no answer)", log, usage, None, over_budget
    if final.stop_reason == "refusal":
        return "I can't help with that request.", log, usage, "refusal", over_budget
    text = "\n".join(b.text for b in final.content if b.type == "text").strip() or "(no answer)"
    if over_budget:
        text = (text + "\n\n" if text and text != "(no answer)" else "") + (
            "(Stopped: today's agent budget or this run's allotment is used up. The answer may be incomplete.)")
        return text or "(no answer)", log, usage, "budget", True
    return text, log, usage, final.stop_reason, False


def run(ctx: core.ToolContext, question: str, *, history: list[dict[str, Any]] | None = None,
        agent: str | None = None, budget: Budget, requested_by: str | None = None,
        client: anthropic.Anthropic | None = None,
        allotment_usd: float | None = None) -> AgentResult:
    """Answer one question. `agent` pins a roster member; None lets the chief allocate. `history` holds earlier
    turns of this chat (role/content dicts). `requested_by` (e.g. user:<id>) is stamped on proposals.
    Pass `allotment_usd` to skip the chief call when the caller already decided the allotment (e.g. tests)."""
    client = client or anthropic.Anthropic()
    spent0 = budget.spent()
    session_id = getattr(ctx, "session_id", None)
    routed = agent is None
    if allotment_usd is not None and agent is not None:
        plan = Allotment(agent, _clamp_allotment(allotment_usd, budget.remaining()), "caller allotment",
                         answer_myself=agent == "chief")
    else:
        plan = allocate(client, question, budget, agent=agent, session_id=session_id)
    if plan.agent not in ROSTER:
        raise ValueError(f"unknown agent {plan.agent!r}; roster: {sorted(ROSTER)}")
    spec: AgentSpec = ROSTER[plan.agent]
    text, log, usage, stop, _ = _run_specialist(
        ctx, question, history=history, spec=spec, budget=budget,
        allotment_usd=plan.allotment_usd, requested_by=requested_by, client=client, session_id=session_id)
    cost = round(budget.spent() - spent0, 6)
    return AgentResult(text, plan.agent, log, usage, cost, stop, routed,
                       allotment_usd=plan.allotment_usd, allotment_reason=plan.reason)
