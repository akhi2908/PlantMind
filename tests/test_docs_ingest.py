"""Document ingest, chunk-to-node links and search, on a small synthetic plant. No LLM, no embedding model."""
from datetime import datetime, timezone

import pytest
import yaml

from knowledge.chunking import HashEmbedder, make_chunks, replace_chunks
from knowledge.graph import PostgresGraph
from knowledge.ingest.documents import ingest_documents
from knowledge.search import search_documents
from shared.provenance import from_pack
from shared.schema import Edge, EdgeType, Node, NodeType, NodeType as N

pytestmark = pytest.mark.db
EMB = HashEmbedder()
NOW = datetime(2026, 6, 1, tzinfo=timezone.utc)

MANUAL = """# Pump manual

## 1. Scope
P-101 moves process water.

## 5. Failure modes
### 5.1 Bearing wear
Rising vibration and rising bearing temperature on TI-100 at constant load point to bearing wear.

### 5.2 Seal leakage
Seal leakage shows as a drop in discharge flow FI-100 and liquid at the seal drain.

## 4. Maintenance
| Task | Interval |
|---|---|
| Bearing inspection | {interval} |
"""


def _plant(g):
    p = from_pack("t")
    for nid, t, props in [("site:s", N.SITE, {"name": "s"}), ("plant:XP", N.PLANT, {"name": "x", "code": "XP"}),
                          ("unit:XP:u1", N.UNIT, {"name": "u1"}),
                          ("eq:XP:P-101", N.EQUIPMENT, {"name": "pump", "equipment_class": "pump"}),
                          ("comp:XP:P-101/seal", N.COMPONENT, {"name": "seal", "component_type": "seal"}),
                          ("tag:XP:TI-100", N.TAG, {"description": "t", "units": "degC", "role": "IND",
                                                     "series_key": "XP:TI-100"}),
                          ("tag:XP:FI-100", N.TAG, {"description": "f", "units": "t/h", "role": "IND",
                                                     "series_key": "XP:FI-100"})]:
        g.upsert_node(Node(id=nid, type=t, props=props, provenance=p))
    for s, d, t in [("site:s", "plant:XP", EdgeType.CONTAINS), ("plant:XP", "unit:XP:u1", EdgeType.CONTAINS),
                    ("unit:XP:u1", "eq:XP:P-101", EdgeType.CONTAINS), ("eq:XP:P-101", "comp:XP:P-101/seal",
                                                                        EdgeType.CONTAINS),
                    ("eq:XP:P-101", "tag:XP:TI-100", EdgeType.HAS_TAG), ("eq:XP:P-101", "tag:XP:FI-100",
                                                                         EdgeType.HAS_TAG)]:
        g.add_edge(Edge(src=s, dst=d, type=t, provenance=p))


@pytest.fixture
def docs(tmp_path):
    (tmp_path / "m").mkdir()
    (tmp_path / "m" / "MAN@A.md").write_text(MANUAL.format(interval="32,000 h"))
    (tmp_path / "m" / "MAN@B.md").write_text(MANUAL.format(interval="16,000 h"))
    (tmp_path / "sop.md").write_text("# SOP\n\n## 3. Start-up\nStart P-101 slowly and watch FI-100.\n")
    (tmp_path / "parts.csv").write_text(
        "part_id,name,equipment_class,fits,stock,min_stock,lead_time_days,unit_cost,currency\n"
        "part:XP:PUMP-SEAL,Seal kit,pump,comp:XP:P-101/seal,1,2,30,900,USD\n")
    base = {"doc_type": "manual", "title": "Pump manual", "author": "a", "describes": ["eq:XP:P-101"]}
    index = {"pack": "t", "documents": [
        {**base, "id": "doc:XP:MAN@B", "revision": "B", "doc_date": "2025-01-01", "file": "m/MAN@B.md",
         "supersedes": "doc:XP:MAN@A"},
        {**base, "id": "doc:XP:MAN@A", "revision": "A", "doc_date": "2020-01-01", "file": "m/MAN@A.md",
         "status": "superseded"},
        {"id": "doc:XP:SOP-U1@C", "doc_type": "sop", "title": "SOP u1", "revision": "C", "doc_date": "2025-01-01",
         "author": "ops", "file": "sop.md", "describes": ["unit:XP:u1", "eq:XP:P-101"]}],
        "spare_parts": [{"plant": "XP", "file": "parts.csv"}]}
    (tmp_path / "index.yaml").write_text(yaml.safe_dump(index))
    return tmp_path


@pytest.fixture
def ingested(conn, docs):
    g = PostgresGraph(conn)
    _plant(g)
    counts = ingest_documents(g, conn, docs, embedder=EMB)
    return g, counts


def test_ingest_creates_nodes_edges_and_chunks(conn, ingested):
    g, counts = ingested
    assert counts["documents"] == 3 and counts["spare_parts"] == 1 and counts["chunks"] > 3
    v = g.view(as_of=NOW)
    b = v.get_node("doc:XP:MAN@B")
    assert b.props["status"] == "current" and b.props["revision"] == "B" and b.props["uri"].endswith("MAN@B.md")
    assert v.get_node("doc:XP:MAN@A").props["status"] == "superseded"
    out = {(e.type, n.id) for e, n in v.neighbors("doc:XP:MAN@B", direction="out")}
    assert (EdgeType.DESCRIBES, "eq:XP:P-101") in out and (EdgeType.SUPERSEDES, "doc:XP:MAN@A") in out
    assert {n.id for _, n in v.neighbors("part:XP:PUMP-SEAL", [EdgeType.FITS])} == {"comp:XP:P-101/seal"}
    # every chunk links to its document and to the described equipment
    rows = conn.execute("SELECT doc_id, node_ids FROM chunks").fetchall()
    assert all("eq:XP:P-101" in r["node_ids"] for r in rows)


def test_chunks_link_to_mentioned_tags(conn, ingested):
    rows = conn.execute("SELECT section, node_ids FROM chunks WHERE doc_id = 'doc:XP:MAN@B'").fetchall()
    by_sec = {r["section"]: r["node_ids"] for r in rows}
    assert "tag:XP:TI-100" in by_sec["5. Failure modes > 5.1 Bearing wear"]
    assert "tag:XP:FI-100" in by_sec["5. Failure modes > 5.2 Seal leakage"]
    assert "tag:XP:FI-100" not in by_sec["5. Failure modes > 5.1 Bearing wear"]


def test_reingest_replaces_instead_of_duplicating(conn, ingested, docs):
    g, first = ingested
    again = ingest_documents(g, conn, docs, embedder=EMB)
    assert again == first
    assert conn.execute("SELECT count(*) AS n FROM chunks").fetchone()["n"] == first["chunks"]


def test_search_finds_symptom_section(conn, ingested):
    g, _ = ingested
    hits = search_documents(conn, g.view(as_of=NOW), "bearing temperature rising vibration", k=3, embedder=EMB)
    assert hits[0].section == "5. Failure modes > 5.1 Bearing wear"
    assert hits[0].doc_type == "manual"


def test_search_filters(conn, ingested):
    g, _ = ingested
    v = g.view(as_of=NOW)
    cur = search_documents(conn, v, "bearing inspection interval", k=10, embedder=EMB, include_superseded=False)
    assert cur and all(h.status == "current" for h in cur)
    both = search_documents(conn, v, "bearing inspection interval", k=10, embedder=EMB)
    assert {h.doc_id for h in both} >= {"doc:XP:MAN@A", "doc:XP:MAN@B"}
    sops = search_documents(conn, v, "start", k=5, embedder=EMB, doc_types=["sop"])
    assert sops and all(h.doc_type == "sop" for h in sops)
    by_node = search_documents(conn, v, "flow", k=10, embedder=EMB, node_ids=["tag:XP:FI-100"])
    assert by_node and all("tag:XP:FI-100" in h.node_ids for h in by_node)


def test_search_never_returns_documents_after_the_clock(conn, ingested):
    g, _ = ingested
    later = datetime(2026, 7, 1, tzinfo=timezone.utc)
    g.upsert_node(Node(id="doc:XP:LOG-1", type=NodeType.DOCUMENT, event_time=later, provenance=from_pack("t"),
                       props={"doc_type": "shift_log", "title": "log"}))
    replace_chunks(conn, "doc:XP:LOG-1", "log", make_chunks("## Night\nBearing temperature alarm on TI-100.", [], {}),
                   EMB)
    q = "bearing temperature alarm"
    assert "doc:XP:LOG-1" not in {h.doc_id for h in search_documents(conn, g.view(as_of=NOW), q, k=10, embedder=EMB)}
    assert "doc:XP:LOG-1" in {h.doc_id for h in search_documents(conn, g.view(as_of=later), q, k=10, embedder=EMB)}


def test_ingest_rejects_unknown_targets(conn, docs):
    g = PostgresGraph(conn)
    with pytest.raises(ValueError, match="describes unknown nodes"):
        ingest_documents(g, conn, docs, embedder=EMB)
