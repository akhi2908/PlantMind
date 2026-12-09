"""Event-driven records on the real site: work orders for every case, shift logs for every operator action,
searchable and revealed by the clock; incremental runs give the same records as one run. Uses the committed record
bodies (no LLM)."""
import os
from datetime import timedelta
from pathlib import Path

import pytest

from docgen.events.collect import collect
from docgen.events.config import Records
from docgen.events.plan import plan
from docgen.events.write import write_records
from knowledge.chunking import HashEmbedder
from knowledge.graph import PostgresGraph
from knowledge.search import search_documents
from shared.data.clock import run_window
from shared.db import connect
from shared.packs import load_pack
from shared.schema import EdgeType, NodeType, parse_id

from .conftest import DEMO_START, PACK, ROOT, amm_run_dir

pytestmark = pytest.mark.db
EMB = HashEmbedder()
DEFAULT_UREA_RUN = ROOT.parent / "ProcessSimulator" / "UreaSim" / "runs" / "demo"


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
        build_site(c, load_pack(PACK), DEMO_START)
        rec = Records(load_pack(PACK))
        g = PostgresGraph(c)
        rp = plan(collect(c, g, rec.pack), rec.config)
        counts = write_records(c, g, rec, rp, embedder=EMB, rebuild=True)
        yield c, g, rec, rp, counts


def _docs(g, doc_type):
    _, end = run_window(g.conn)
    return [d for d in g.view(as_of=end).find_nodes(NodeType.DOCUMENT, limit=10000)
            if d.props["doc_type"] == doc_type]


def test_every_case_has_a_work_order(site):
    c, g, rec, rp, counts = site
    assert counts["missing_bodies"] == 0, "record bodies missing: run `python -m docgen.events generate`"
    _, end = run_window(c)
    view = g.view(as_of=end)
    cases = view.find_nodes(NodeType.CASE, limit=1000)
    assert cases
    for case in cases:
        wos = view.neighbors(case.id, [EdgeType.SPAWNED], "out")
        assert len(wos) == 1, case.id
        _, wo = wos[0]
        assert wo.event_time > case.event_time
        assert view.neighbors(wo.id, [EdgeType.TARGETS], "out")
        if case.props["status"] == "closed":
            assert wo.props["status"] == "closed"
    assert counts["work_orders"] == len(cases)
    assert len(_docs(g, "work_order")) == len(cases)
    assert len(_docs(g, "work_order_report")) == sum(c.props["status"] == "closed" for c in cases)


def test_every_operator_action_is_in_its_shift_log(site):
    c, g, rec, rp, _ = site
    logs = {(parse_id(d.id)[1], d.props["attributes"]["key"]): d for d in _docs(g, "shift_log")}
    assert len(logs) == len(rp.shifts)
    actions = rp.timeline.actions
    assert actions
    for a in actions:
        shift = next(s for s in rp.shifts if s.plant == a.plant and s.start <= a.time < s.end)
        doc = logs[(a.plant, shift.key)]
        text = " ".join(r["text"] for r in c.execute("SELECT text FROM chunks WHERE doc_id = %s", (doc.id,)))
        assert a.tag.split(".")[0] in text, (a.tag, doc.id)


def test_fouling_work_order_is_searchable_and_revealed_by_the_clock(site):
    """The ammonia cooler-fouling case's work order and completion report can be found and cited (track D)."""
    c, g, rec, rp, _ = site
    _, end = run_window(c)
    view = g.view(as_of=end)
    case = next(n for n in view.find_nodes(NodeType.CASE)
                if any(nb.id == "fm:AMM:cooler-fouling" for _, nb in view.neighbors(n.id, [EdgeType.SUSPECTS], "out")))
    (_, wo), = view.neighbors(case.id, [EdgeType.SPAWNED], "out")
    (_, eq), = view.neighbors(wo.id, [EdgeType.TARGETS], "out")
    number = parse_id(wo.id)[2]
    hits = search_documents(c, view, "water cooler fouling work order findings", k=10, embedder=EMB,
                            node_ids=[eq.id], doc_types=["work_order", "work_order_report"])
    found = {h.doc_id for h in hits}
    assert f"doc:AMM:{number}@A" in found and f"doc:AMM:{number}-CR@A" in found, found
    report = next(h for h in hits if h.doc_id == f"doc:AMM:{number}-CR@A")
    assert report.uri
    sections = {r["section"] for r in c.execute("SELECT section FROM chunks WHERE doc_id = %s", (report.doc_id,))}
    assert any("Findings" in x for x in sections), sections                 # citable by section
    # Before the job was closed the report does not exist yet, and the work order shows in progress.
    closed_at = view.get_node(wo.id).props["closed_at"]
    before = g.view(as_of=wo.event_time + timedelta(hours=1))
    assert before.get_node(wo.id).props["status"] == "in_progress" and closed_at is not None
    early = {h.doc_id for h in search_documents(c, before, "water cooler fouling work order findings", k=10,
                                                embedder=EMB, node_ids=[eq.id])}
    assert f"doc:AMM:{number}@A" in early and f"doc:AMM:{number}-CR@A" not in early


def test_incremental_runs_write_the_same_records(site):
    c, g, rec, rp, _ = site
    _, end = run_window(c)

    def snapshot():
        view = g.view(as_of=end)
        docs = sorted((d.id, d.event_time) for d in view.find_nodes(NodeType.DOCUMENT, limit=10000)
                      if d.provenance.actor.startswith("records:"))
        wos = sorted((w.props["attributes"]["key"], w.event_time, w.props["status"], w.props["closed_at"])
                     for w in view.find_nodes(NodeType.WORK_ORDER, limit=1000))
        return [(parse_id(i)[1], i.split(":")[-1].split("-")[0], t) for i, t in docs], wos
    one_shot = snapshot()
    write_records(c, g, rec, rp, embedder=EMB, rebuild=True)
    start = rp.timeline.start
    for day in (12, 20, 27):
        step = plan(collect(c, g, rec.pack, start + timedelta(days=day)), rec.config)
        write_records(c, g, rec, step, embedder=EMB)
    write_records(c, g, rec, rp, embedder=EMB)
    assert snapshot() == one_shot
