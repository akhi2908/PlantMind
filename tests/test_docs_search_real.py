"""End to end on the committed documents of the pack with the real embedding model: a search for a symptom returns
the right manual section. Needs the AMM run (for the registry) and the fastembed model (downloaded on first use)."""
from datetime import datetime, timezone

import pytest

from knowledge.graph import PostgresGraph
from knowledge.ingest.documents import ingest_documents
from knowledge.ingest.registry import ingest_pack
from knowledge.search import search_documents
from shared.packs import load_pack
from simulator_service.adapters.plantsim import ADAPTERS

from .conftest import PACK

pytestmark = pytest.mark.db
NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)


@pytest.fixture(scope="module")
def embedder():
    pytest.importorskip("fastembed")
    from knowledge.chunking import FastEmbedder
    try:
        return FastEmbedder()
    except Exception as e:       # no network on first use
        pytest.skip(f"embedding model unavailable: {e}")


CASES = [
    # (symptom query, manual it must come from first, words of the failure-mode section expected in the top 5,
    #  optional equipment scope as an agent investigating that equipment would pass it)
    ("water cooler outlet temperature creeping up while cooling water flow is unchanged", "AMM:MAN-HEAT-EXCHANGER",
     "fouling"),
    ("rising bearing temperature and vibration on the recycle compressor", "AMM:MAN-COMPRESSOR", "bearing wear",
     ["eq:AMM:K-402"]),
    # names no plant, so either plant's valve manual is right
    ("control valve sticks then jumps, controller output saw-tooth and loop oscillates", "MAN-CONTROL-VALVE",
     "stiction"),
    ("first bed temperature rise falling, makeup gas oxygenates up", "AMM:MAN-REACTOR", "poisoning"),
    ("recycle pump delivers less flow at the same speed", "UREA:MAN-PUMP", "capacity loss", ["eq:UREA:LV-501"]),
    ("evaporator vacuum getting worse, melt concentration falling", "UREA:MAN-HEAT-EXCHANGER", "vacuum loss"),
]


def test_symptom_search_returns_manual_section(conn, amm_run, embedder):
    pack = load_pack(PACK)
    specs = {p.code: {t.tag: t for t in ADAPTERS[p.adapter].open_run_tags(pack.run_dir(p.code))}
             for p in pack.manifest.plants}
    g = PostgresGraph(conn)
    ingest_pack(g, pack, specs)
    ingest_documents(g, conn, pack.root / "documents", embedder=embedder)
    view = g.view(as_of=NOW)
    for query, doc, section_words, *scope in CASES:
        hits = search_documents(conn, view, query, k=5, embedder=embedder, doc_types=["manual"],
                                include_superseded=False, node_ids=scope[0] if scope else None)
        seen = [(h.doc_id, h.section) for h in hits]
        ours = [f"{doc}@" in h.doc_id.replace("doc:", ":") for h in hits]
        assert hits and ours[0], (query, seen)
        assert any(o and section_words in h.section.lower() for o, h in zip(ours, hits)), (query, seen)
