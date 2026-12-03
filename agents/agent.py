"""The thin-slice agent: one Claude agent with three tools, run by our own loop (the SDK's tool runner).

Process knowledge comes from the graph and the pack through tools, never from this prompt. The system
prompt and tool definitions are frozen so they cache; the plant clock goes in the user turn.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import anthropic
from anthropic import beta_tool

from agents.tools import core
from agents.tools.spec import FindAlertsInput, SubgraphInput, TagHistoryInput
from shared.schema import NodeType

MODEL = "claude-opus-5-5"
EFFORT = "high"
MAX_ITERATIONS = 12

SYSTEM = """You are an operations and reliability assistant for an industrial plant. You help engineers \
understand what the plant is doing and why, using only the plant's data.

How to work:
- Use the tools. Find the relevant equipment and its tags with get_subgraph (start from a plant, unit or \
equipment id, or from an alert), check alerts with find_alerts, and look at trends with get_tag_history.
- Alerts carry a suggested failure mode with a confidence. Treat it as a hypothesis: check it against the \
trends and the failure mode's signature tags (edges `indicated_by`) before you agree or disagree.
- Separate what the data shows from what you infer, and say how confident you are.
- Cite the ids you relied on (alert, case, equipment, tag, failure mode ids) so the engineer can check them.
- You can only see data up to the plant clock given in each message. Never speculate about the future.
- If the data cannot answer the question, say so.
- Answer in plain language for a plant engineer. Keep it short: findings first, then evidence."""


@dataclass
class AgentResult:
    text: str
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    usage: dict[str, int] = field(default_factory=dict)
    stop_reason: str | None = None


def _tools(ctx: core.ToolContext, log: list[dict[str, Any]]):
    def call(name: str, fn, inp) -> str:
        log.append({"tool": name, "input": inp.model_dump(mode="json")})
        try:
            return fn(ctx, inp).model_dump_json()
        except (core.ToolError, ValueError) as e:
            log[-1]["error"] = str(e)
            return json.dumps({"error": str(e)})

    @beta_tool
    def get_tag_history(tag_id: str, hours_back: float = 24, resample_minutes: int = 30) -> str:
        """Trend of one tag up to the plant clock: mean of good values per interval, with first, last, min, max.

        Args:
            tag_id: Tag node id, e.g. tag:<PLANT>:<TAG>.
            hours_back: Length of the window ending at the plant clock, in hours.
            resample_minutes: Interval for averaging, in minutes.
        """
        return call("get_tag_history", core.get_tag_history,
                    TagHistoryInput(tag_id=tag_id, hours_back=hours_back, resample_minutes=resample_minutes))

    @beta_tool
    def get_subgraph(node_id: str, depth: int = 1, node_types: list[str] | None = None) -> str:
        """Neighbourhood of a node in the plant knowledge graph: nodes with their properties, and edges.

        Args:
            node_id: Any node id, e.g. plant:<PLANT>, unit:<PLANT>:<UNIT>, eq:<PLANT>:<EQUIPMENT>, an alert id.
            depth: Hops to follow in both directions (1 to 3).
            node_types: Optional filter, e.g. ["equipment", "tag", "failure_mode", "alert", "case"].
        """
        return call("get_subgraph", core.get_subgraph,
                    SubgraphInput(node_id=node_id, depth=depth, node_types=node_types))

    @beta_tool
    def find_alerts(equipment_id: str | None = None, hours_back: float = 72, limit: int = 20) -> str:
        """Alerts up to the plant clock, newest first, with fired tags, suggested failure modes and case.

        Args:
            equipment_id: Optional equipment node id to filter on, e.g. eq:<PLANT>:<EQUIPMENT>.
            hours_back: How far back to look, in hours.
            limit: Maximum number of alerts.
        """
        return call("find_alerts", core.find_alerts,
                    FindAlertsInput(equipment_id=equipment_id, hours_back=hours_back, limit=limit))

    return [get_tag_history, get_subgraph, find_alerts]


def ask(ctx: core.ToolContext, question: str, history: list[dict[str, Any]] | None = None,
        client: anthropic.Anthropic | None = None) -> AgentResult:
    """Answer one user question. `history` holds earlier turns of this chat (role/content dicts)."""
    client = client or anthropic.Anthropic()
    plants = sorted(n.id for n in ctx.view.find_nodes(NodeType.PLANT))
    clock_note = f"[Plant clock: {ctx.reader.now():%Y-%m-%d %H:%M} UTC. Plants: {', '.join(plants)}]"
    messages = list(history or []) + [{"role": "user", "content": f"{clock_note}\n\n{question}"}]
    log: list[dict[str, Any]] = []
    runner = client.beta.messages.tool_runner(
        model=MODEL, max_tokens=16000, max_iterations=MAX_ITERATIONS,
        system=SYSTEM, tools=_tools(ctx, log), messages=messages,
        output_config={"effort": EFFORT}, cache_control={"type": "ephemeral"},
        betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    usage = dict.fromkeys(("input_tokens", "output_tokens", "cache_read_input_tokens",
                           "cache_creation_input_tokens"), 0)
    final = None
    for final in runner:                     # one message per model call; sum usage across the loop
        for k in usage:
            usage[k] += getattr(final.usage, k, 0) or 0
    if final is None:
        return AgentResult("(no answer)", log, usage, None)
    if final.stop_reason == "refusal":
        return AgentResult("I can't help with that request.", log, usage, final.stop_reason)
    text = "\n".join(b.text for b in final.content if b.type == "text").strip()
    return AgentResult(text or "(no answer)", log, usage, final.stop_reason)
