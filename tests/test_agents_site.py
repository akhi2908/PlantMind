"""Agent tools on the whole site (both plants, real pack and demo runs), read through a session clock."""
import os
from datetime import timedelta
from pathlib import Path

import pytest

from shared.data import clock
from shared.db import connect
from shared.packs import load_pack

from .conftest import DEMO_START, PACK, ROOT, amm_run_dir

DEFAULT_UREA_RUN = ROOT.parent / "ProcessSimulator" / "UreaSim" / "runs" / "demo"

pytestmark = pytest.mark.db


@pytest.fixture(scope="module")
def site(db_url):
    urea = Path(os.environ.get("PLANTMIND_UREA_RUN", DEFAULT_UREA_RUN))
    amm = amm_run_dir()
    if amm is None or not (urea / "historian.parquet").exists():
        pytest.skip("AmmoniaSim and UreaSim demo runs needed (PLANTMIND_AMM_RUN, PLANTMIND_UREA_RUN)")
    os.environ.setdefault("PLANTMIND_AMM_RUN", str(amm))
    os.environ.setdefault("PLANTMIND_UREA_RUN", str(urea))
    from simulator_service.site import build_site
    with connect(db_url) as c:
        c.execute("TRUNCATE ts_points, ts_snapshot, ts_journal, plant_commands, analytics_baselines, llm_spend, plant_agent_runs, ts_tags, runs, plant_clock, edges, nodes, chunks RESTART IDENTITY CASCADE")
        pack = load_pack(PACK)
        build_site(c, pack, DEMO_START)
        try:
            from knowledge.chunking import FastEmbedder
            embedder = FastEmbedder()
        except Exception as e:      # fastembed missing, or no network on first use
            pytest.skip(f"embedding model unavailable: {e}")
        from knowledge.graph import PostgresGraph
        from knowledge.ingest.documents import ingest_documents
        ingest_documents(PostgresGraph(c), c, pack.root / "documents", embedder=embedder)
        yield c


def _ctx_at(c, day: float):
    from agents.tools import core
    start, _ = clock.run_window(c)
    sid = clock.create_session(c, "t", playing=False, mode="replay")
    clock.seek(c, sid, start + timedelta(days=day))
    return core.ToolContext(c, sid)


def test_find_alerts_carries_explanations(site):
    from agents.tools import core
    from agents.tools.spec import FindAlertsInput
    ctx = _ctx_at(site, 14.8)
    urea = core.find_alerts(ctx, FindAlertsInput(plant="UREA", hours_back=0.3 * 24, limit=100)).alerts
    assert urea and all(a.equipment_id.startswith("eq:UREA:") for a in urea)
    upstream = [a for a in urea if a.explanation == "upstream_plant"]
    assert upstream, "no urea alert in the makeup-cut window comes back as upstream_plant"
    for a in upstream:
        targets = {x.target_id: x for x in a.explained_by}
        assert "tag:AMM:FIC-101.SP" in targets
        op = targets["tag:AMM:FIC-101.SP"]
        assert op.kind == "operator_action" and op.lag_minutes is not None and op.lag_minutes >= 0
        assert any(x.kind == "upstream_alert" and x.target_id.startswith("alert:") for x in a.explained_by)
    assert {a.category for a in urea} <= {"process", "data_quality", "control_loop"}


def _fouling_case(view):
    from shared.schema import EdgeType, NodeType
    return next(n for n in view.find_nodes(NodeType.CASE)
                if any(nb.id == "fm:AMM:cooler-fouling" for _, nb in view.neighbors(n.id, [EdgeType.SUSPECTS], "out")))


def test_search_documents_and_procedure(site):
    from agents.tools import core
    from agents.tools.spec import GetProcedureInput, SearchDocumentsInput
    ctx = _ctx_at(site, 27)
    eq = "eq:AMM:H-583"
    hits = core.search_documents(ctx, SearchDocumentsInput(query="fouling symptoms and cleaning", node_ids=[eq],
                                                           doc_types=["manual"])).hits
    assert hits and all(h.doc_type == "manual" and eq in h.node_ids for h in hits)
    assert all(h.doc_id.startswith("doc:AMM:") and h.section for h in hits)
    proc = core.get_procedure(ctx, GetProcedureInput(task="reduce makeup gas rate", node_id=eq)).sections
    assert proc and all(p.doc_id.startswith("doc:AMM:SOP-") and p.status == "current" for p in proc)
    assert all(len(p.text) >= 50 for p in proc)


def _proposal_ctx(site, day):
    from agents.tools import core
    from shared.schema import NodeType
    c = site
    c.execute("DELETE FROM edges WHERE src LIKE 'prop:%%' OR dst LIKE 'wo:%%' OR src LIKE 'wo:%%'")
    c.execute("DELETE FROM nodes WHERE type IN ('proposal', 'work_order') OR actor LIKE 'agent:%%'")
    return _ctx_at(c, day)


def test_moment_3_propose_approve_reject_expire(site):
    """Moment 3 without the LLM: an agent's work order and setpoint proposals; one approved (a work order appears in
    the graph), one rejected, an unhandled one expires after 24 h of plant time; visitors can't decide."""
    from agents import approvals
    from agents.tools import core
    from agents.tools.spec import (FindProposalsInput, FindWorkOrdersInput, ProposeSetpointChangeInput,
                                   ProposeWorkOrderInput)
    ctx = _proposal_ctx(site, 26.5)
    case = _fouling_case(ctx.view)
    wo_p = core.propose_work_order(ctx, ProposeWorkOrderInput(
        title="Clean water cooler tube side", reason=f"Fouling trend, see {case.id}", equipment_id="eq:AMM:H-583",
        priority="high", estimated_cost=18000, case_id=case.id), agent="reliability", requested_by="user:v1")
    sp_p = core.propose_setpoint_change(ctx, ProposeSetpointChangeInput(
        tag_id="tag:AMM:TIC-302.SP", value=400, reason="Hold outlet temperature while the cooler is fouled"),
        agent="operations")
    late = core.propose_setpoint_change(ctx, ProposeSetpointChangeInput(
        tag_id="tag:AMM:FIC-101.SP", value=90, reason="Trim makeup gas while the cooler is fouled"),
        agent="operations")
    assert wo_p.status == sp_p.status == "pending" and wo_p.case_id == case.id
    assert wo_p.requested_by == "user:v1" and sp_p.requested_by == "agent:operations"
    assert sp_p.payload["units"] == "degC" and sp_p.payload["current"] is not None
    assert (wo_p.expires_at - wo_p.created).total_seconds() == 24 * 3600

    with pytest.raises(approvals.NotAllowed):
        approvals.decide(site, ctx.session_id, wo_p.proposal_id, approve=True, user_id="v1", role="visitor")
    with pytest.raises(approvals.ProposalNotFound):
        approvals.decide(site, ctx.session_id, "prop:PRP-999999", approve=True, user_id="a1")

    out = approvals.decide(site, ctx.session_id, wo_p.proposal_id, approve=True, user_id="a1")
    assert out["status"] == "approved" and out["work_order_id"].startswith("wo:")
    assert out["decided_by"] == "user:a1"
    approvals.decide(site, ctx.session_id, sp_p.proposal_id, approve=False, user_id="a1", note="not now")
    with pytest.raises(approvals.ApprovalError):                                    # already decided
        approvals.decide(site, ctx.session_id, sp_p.proposal_id, approve=True, user_id="a1")

    wos = core.find_work_orders(ctx, FindWorkOrdersInput(equipment_id="eq:AMM:H-583")).work_orders
    assert [w.work_order_id for w in wos] == [out["work_order_id"]]
    assert wos[0].case_id == case.id and wos[0].source == "human" and wos[0].cost == 18000

    by_id = {p.proposal_id: p for p in core.find_proposals(ctx, FindProposalsInput()).proposals}
    assert by_id[wo_p.proposal_id].work_order_id == out["work_order_id"]
    assert by_id[wo_p.proposal_id].decided_by == "user:a1"
    assert by_id[sp_p.proposal_id].status == "rejected"
    # The batch data's latest time is days later, so the unhandled one has expired, but not yet at this clock.
    assert by_id[late.proposal_id].status == "pending"
    clock.seek(site, ctx.session_id, late.created + timedelta(hours=25))
    after = {p.proposal_id: p for p in core.find_proposals(ctx, FindProposalsInput()).proposals}
    assert after[late.proposal_id].status == "expired" and after[late.proposal_id].decided_by == "system:expiry"
    with pytest.raises(approvals.ApprovalError, match="expired"):
        approvals.decide(site, ctx.session_id, late.proposal_id, approve=True, user_id="a1")
    # Approved setpoint changes are logged only: nothing is written to the time series.
    assert site.execute("SELECT count(*) n FROM ts_points WHERE series_key = 'AMM:TIC-302.SP' AND value = 400"
                        ).fetchone()["n"] == 0
    assert site.execute("SELECT count(*) n FROM plant_commands").fetchone()["n"] == 0     # batch data


def test_setpoint_rules(site):
    from agents.tools import core
    from agents.tools.spec import ProposeSetpointChangeInput
    ctx = _proposal_ctx(site, 20)
    for tag, value, why in (("tag:UREA:FIC-102.SP", 50, "written by a controller"),
                            ("tag:AMM:TIC-302.MODE", 2, "mode is 0"),
                            ("tag:AMM:TIC-302.SP", 9999, "outside the range"),
                            ("tag:AMM:FIC-101.PV", 50, "not a setpoint")):
        with pytest.raises(core.ToolError, match=why):
            core.propose_setpoint_change(ctx, ProposeSetpointChangeInput(tag_id=tag, value=value,
                                                                         reason="test proposal"), agent="t")


def test_open_case_and_shift_logs(site):
    from agents.tools import core
    from agents.tools.spec import FindShiftLogsInput, FindAlertsInput, OpenCaseInput
    from shared.schema import EdgeType
    ctx = _proposal_ctx(site, 26.5)
    alert = core.find_alerts(ctx, FindAlertsInput(equipment_id="eq:AMM:H-583", hours_back=24 * 30)).alerts[0]
    out = core.open_case(ctx, OpenCaseInput(title="Cooler performance loss", summary="Outlet temperature rising",
                                            equipment_id="eq:AMM:H-583", failure_mode_ids=["fm:AMM:cooler-fouling"],
                                            alert_ids=[alert.alert_id], confidence=0.6), agent="diagnostics")
    n = ctx.view.get_node(out.case_id)
    assert n.provenance.source.value == "agent" and n.provenance.confidence == 0.6 and n.session_id is None
    assert ctx.view.neighbors(out.case_id, [EdgeType.SUSPECTS], "out")
    with pytest.raises(core.ToolError):
        core.open_case(ctx, OpenCaseInput(title="x" * 5, summary="y" * 10, equipment_id="eq:AMM:NOPE",
                                          confidence=0.5), agent="d")
    assert core.find_shift_logs(ctx, FindShiftLogsInput(plant="AMM")).entries == []     # none until track F
