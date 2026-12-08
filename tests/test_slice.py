"""Thin slice, end to end on the real AmmoniaSim demo run: pack validates, loads, ingests, analytics open cases."""
import pytest

from analytics import run as analytics_run
from knowledge.graph import PostgresGraph
from knowledge.ingest.registry import ingest_pack
from shared.data import clock
from shared.packs import load_pack, simulator_tags_for, validate_pack
from shared.schema import EdgeType, NodeType
from simulator_service.adapters.plantsim import PlantSimAdapter
from simulator_service.writer import load_run

from .conftest import DEMO_START, PACK


def tag_specs(pack, amm_tags):
    """Tag specs for every plant in the pack: AMM from the loaded run, the others from their run's tag list."""
    specs = {"AMM": {t.tag: t for t in amm_tags}}
    for p in pack.manifest.plants:
        if p.code not in specs:
            try:
                specs[p.code] = {t.tag: t for t in PlantSimAdapter().open_run_tags(pack.run_dir(p.code))}
            except (LookupError, FileNotFoundError):
                pytest.skip(f"no run for plant {p.code} (set {p.run_env})")
    return specs


def test_pack_validates_against_simulator(amm_run):
    pack = load_pack(PACK)
    report = validate_pack(pack, simulator_tags_for(pack))
    assert report.ok, report.errors


@pytest.mark.db
def test_slice_end_to_end(conn, amm_run):
    pack = load_pack(PACK)
    run = PlantSimAdapter().open_run(amm_run)
    load_run(conn, "AMM", run, DEMO_START)
    g = PostgresGraph(conn)
    counts = ingest_pack(g, pack, tag_specs(pack, run.tags))
    assert counts["nodes"] > 80
    out = analytics_run.run(conn, g, "AMM")
    assert out["alerts"] > 0 and out["cases"] > 0

    _, end = clock.run_window(conn)
    view = g.view(as_of=end)
    cases = view.find_nodes(NodeType.CASE)
    for c in cases:                                       # every case suspects a failure mode and has alerts
        assert view.neighbors(c.id, [EdgeType.SUSPECTS], "out")
        assert view.neighbors(c.id, [EdgeType.OPENED], "in")
    # Re-running replaces analytics output instead of duplicating it.
    analytics_run.clear(g)
    again = analytics_run.run(conn, g, "AMM")
    assert again["alerts"] == out["alerts"]
    assert len(g.view(as_of=end).find_nodes(NodeType.ALERT)) == out["alerts"]


@pytest.mark.db
def test_agent_tools_respect_the_clock(conn, amm_run):
    from agents.tools import core
    from agents.tools.spec import FindAlertsInput, SubgraphInput, TagHistoryInput

    pack = load_pack(PACK)
    run = PlantSimAdapter().open_run(amm_run)
    load_run(conn, "AMM", run, DEMO_START)
    g = PostgresGraph(conn)
    ingest_pack(g, pack, tag_specs(pack, run.tags))
    analytics_run.run(conn, g, "AMM")
    sid = clock.create_session(conn, "t", playing=False, mode="replay")
    ctx = core.ToolContext(conn, sid)

    assert core.find_alerts(ctx, FindAlertsInput(hours_back=24 * 60)).alerts == []    # clock at run start
    t = clock.next_event_time(conn, sid)
    clock.seek(conn, sid, t)
    found = core.find_alerts(ctx, FindAlertsInput(hours_back=24 * 60)).alerts
    assert found and all(a.time <= t for a in found)
    assert all(a.cleared_at is None or a.cleared_at <= t for a in found)

    hist = core.get_tag_history(ctx, TagHistoryInput(tag_id=found[0].tags[0]["tag_id"], hours_back=12))
    assert hist.points and hist.points[-1][0] <= t

    sub = core.get_subgraph(ctx, SubgraphInput(node_id=found[0].alert_id, depth=1))
    assert any(n["type"] == "equipment" for n in sub.nodes)
    with pytest.raises(core.ToolError):
        core.get_tag_history(ctx, TagHistoryInput(tag_id="tag:AMM:NOPE"))


def test_registry_seed_finds_drawn_equipment():
    from pathlib import Path
    ps = Path(__file__).resolve().parents[2] / "ProcessSimulator"
    unit = ps / "UreaSim"
    if not (unit / "runs" / "demo" / "tags.csv").exists():
        pytest.skip("UreaSim demo run not found")
    ids = {e.id for e in PlantSimAdapter().registry_seed(unit / "runs" / "demo", unit).equipment}
    assert {"R-201", "E-201", "E-202", "D-401", "T-100", "T-501", "T-601", "E-701", "K-101"} <= ids
    assert not any(i.startswith(("AIC", "FIC", "TIC", "PIC", "LIC")) for i in ids)
