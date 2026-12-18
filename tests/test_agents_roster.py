"""Roster, tool registry and budgets, without the LLM or the database."""
import json

import pytest

from agents import orchestrator
from agents.roster import ALLOCATOR_SYSTEM, DEFAULT_AGENT, PROPOSE_TOOLS, ROSTER, ROUTER_SYSTEM
from agents.tools import core, registry


def test_roster_shape():
    assert set(ROSTER) == {"chief", "diagnostics", "reliability", "operations"}
    assert DEFAULT_AGENT == "chief"
    for a in ROSTER.values():
        assert set(a.tools) <= set(registry.TOOLS), a.name
        assert a.effort in ("low", "medium", "high")
        assert ("Proposals:" in a.system) == any(t in PROPOSE_TOOLS for t in a.tools)
        assert a.name in ALLOCATOR_SYSTEM
        assert a.name in ROUTER_SYSTEM
    assert "propose_setpoint_change" in ROSTER["operations"].tools
    assert "propose_work_order" in ROSTER["reliability"].tools
    assert "open_case" in ROSTER["diagnostics"].tools
    assert not any(t in PROPOSE_TOOLS for t in ROSTER["chief"].tools)
    assert "economics" not in ROSTER and "compliance" not in ROSTER and "supervisor" not in ROSTER


def test_public_roster_lists_capabilities():
    """Roster contract for GET /api/agents / Agents home (no DB)."""
    from agents.roster import public_roster
    rows = public_roster()
    assert {r["name"] for r in rows} == set(ROSTER)
    for r in rows:
        assert r["title"] and r["covers"] and r["effort"] in ("low", "medium", "high")
        assert isinstance(r["can_propose"], bool) and isinstance(r["can_open_case"], bool)
        assert r["can_propose"] == any(t in PROPOSE_TOOLS for t in r["tools"])
        assert r["can_open_case"] == ("open_case" in r["tools"])
        assert r["plant_worker"] == (r["name"] == "reliability")


def test_prompts_and_tools_are_frozen():
    """Same agent, same bytes: the cached prefix (tools, then system) never varies between runs or sessions."""
    def defs(sid):
        return json.dumps([t.to_dict() for t in registry.build(ROSTER["reliability"].tools,
                                                               core.ToolContext(None, sid), [], "reliability")])
    assert defs("s-1") == defs("s-2")
    assert "Plant clock" not in ROSTER["reliability"].system


def test_tool_errors_go_back_to_the_model():
    from anthropic.lib.tools import ToolError
    log: list = []
    tool = registry.build(("get_subgraph",), core.ToolContext(None, "s"), log, "t")[0]
    with pytest.raises(ToolError):
        tool.call({"node_id": "eq:X:Y", "depth": 9})            # depth out of range
    assert log and "error" in log[0]


def test_budgets_are_daily(tmp_path, monkeypatch):
    a, b = orchestrator.chat_budget("u1"), orchestrator.chat_budget("u2")
    assert a.job != b.job and a.job.startswith("chat:u1:") and a.cap_usd == 2.0
    assert orchestrator.plant_budget().job.startswith("plant:") and orchestrator.plant_budget().cap_usd == 3.0


def test_clamp_allotment():
    assert orchestrator._clamp_allotment(0.5, 2.0) == pytest.approx(0.5)
    assert orchestrator._clamp_allotment(5.0, 0.4) == pytest.approx(0.4)
    assert orchestrator._clamp_allotment(0.01, 2.0) == pytest.approx(orchestrator.MIN_ALLOTMENT_USD)
    assert orchestrator._clamp_allotment(0.5, 0.0) == 0.0
