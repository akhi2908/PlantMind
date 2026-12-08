"""The demo moments with the real model (costs money: opt in with PLANTMIND_LLM_TESTS=1). Charged to the
$2/day chat budget of user `llm-tests`. Uses the dev database (the site must be built and documents ingested)."""
import os
import re
from datetime import timedelta

import pytest

from shared.env import load_env

pytestmark = pytest.mark.skipif(os.environ.get("PLANTMIND_LLM_TESTS") != "1",
                                reason="LLM tests cost money; set PLANTMIND_LLM_TESTS=1")


@pytest.fixture(scope="module")
def dev():
    load_env()
    from shared.db import connect
    with connect() as c:
        yield c


def _session(c, day):
    from agents.tools import core
    from shared.data import clock
    start, _ = clock.run_window(c)
    sid = clock.create_session(c, "llm-tests", playing=False, mode="replay")
    clock.seek(c, sid, start + timedelta(days=day))
    return core.ToolContext(c, sid)


def _ask(ctx, q, agent=None):
    from agents import orchestrator
    r = orchestrator.run(ctx, q, agent=agent, budget=orchestrator.chat_budget("llm-tests"),
                         requested_by="user:llm-tests")
    print(f"\n--- {r.agent} (${r.cost_usd:.3f}, {len(r.tool_calls)} tool calls)\n{r.text}")
    return r


def test_moment_2_investigation_cites_manual_and_work_order(dev):
    ctx = _session(dev, 26.6)
    r = _ask(ctx, "What's wrong with the ammonia plant's water cooler? Has this happened before?")
    assert re.search(r"doc:[A-Z]+:MAN-[A-Z-]+@\w+", r.text), "no manual cited"
    assert any(t["tool"] == "find_work_orders" for t in r.tool_calls)
    if dev.execute("SELECT 1 FROM nodes WHERE type = 'work_order' LIMIT 1").fetchone():
        assert re.search(r"wo:WO-\d+", r.text), "no work order cited"


def test_moment_3_agent_proposes(dev):
    ctx = _session(dev, 26.6)
    r = _ask(ctx, "Please raise a work order to fix the water cooler problem, and propose a setpoint change to "
                  "limit its impact until then.", agent="reliability")
    made = {t["tool"] for t in r.tool_calls if "result" in t}
    assert "propose_work_order" in made, r.tool_calls


def test_moment_4_cross_plant(dev):
    ctx = _session(dev, 14.9)
    r = _ask(ctx, "Why did urea plant alerts rise around now?")
    text = r.text.lower()
    assert "amm" in text and ("fic-101" in text or "makeup" in text), r.text
