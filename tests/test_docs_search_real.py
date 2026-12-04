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
    # (symptom query, manual it must come from first, words of the failure-mode section expected in the top 5)
    ("water cooler outlet temperature creeping up and separator getting warmer", "MAN-HEAT-EXCHANGER", "fouling"),
    ("rising bearing temperature and vibration on the recycle compressor", "MAN-COMPRESSOR", "bearing wear"),
    ("control valve sticks then jumps, controller output saw-tooth and loop oscillates", "MAN-CONTROL-VALVE",
     "stiction"),
    ("first bed temperature rise falling, makeup gas oxygenates up", "MAN-REACTOR", "poisoning"),
]


def test_symptom_search_returns_manual_section(conn, amm_run, embedder):
    pack = load_pack(PACK)
    specs = {p.code: {t.tag: t for t in ADAPTERS[p.adapter].open_run_tags(pack.run_dir(p.code))}
             for p in pack.manifest.plants}
    g = PostgresGraph(conn)
    ingest_pack(g, pack, specs)
    ingest_documents(g, conn, pack.root / "documents", embedder=embedder)
    view = g.view(as_of=NOW)
    for query, doc, section_words in CASES:
        hits = search_documents(conn, view, query, k=5, embedder=embedder, doc_types=["manual"],
                                include_superseded=False)
        seen = [(h.doc_id, h.section) for h in hits]
        assert hits and f":{doc}@" in hits[0].doc_id, (query, seen)
        assert any(f":{doc}@" in h.doc_id and section_words in h.section.lower() for h in hits), (query, seen)
