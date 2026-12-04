"""Load a pack's documents into the graph and the chunk store (shared records, no session).

    python -m knowledge.ingest.documents packs/<pack>

Reads `documents/index.yaml` (see `manifest.py`): one document node per revision, `describes` edges to the assets
it covers, `supersedes` edges to the revision it replaces, text chunks with embeddings linked to the document and
to the nodes each chunk mentions; spare parts as nodes with `fits` edges. Run after the registry ingest. Re-running
replaces everything this ingest wrote before.
"""
from __future__ import annotations

import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg

from knowledge.chunking import Embedder, make_chunks, replace_chunks
from knowledge.graph import Graph
from knowledge.ingest.manifest import DocumentIndex, load_index
from shared.env import ROOT
from shared.provenance import Provenance, Source
from shared.schema import Edge, EdgeType, Node, NodeType, parse_id

FAR_FUTURE = datetime(9999, 1, 1, tzinfo=timezone.utc)
MENTION_TYPES = (NodeType.EQUIPMENT, NodeType.TAG, NodeType.COMPONENT)


def provenance(pack: str) -> Provenance:
    """Plant documents and business records: treated as the site's own controlled records."""
    return Provenance(source=Source.HUMAN, confidence=1.0, actor=f"docs:{pack}", method="document-ingest")


def _mentions(graph: Graph) -> dict[str | None, dict[str, str]]:
    """{plant: {token: node id}} for equipment, components (as 'P-101/seal') and tags of every plant."""
    view = graph.view(as_of=FAR_FUTURE)
    out: dict[str | None, dict[str, str]] = {}
    for t in MENTION_TYPES:
        for n in view.find_nodes(t, limit=100000):
            _, plant, local = parse_id(n.id)
            out.setdefault(plant, {})[local] = n.id
    return out


def _uri(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def ingest_documents(graph: Graph, conn: psycopg.Connection, documents_dir: str | Path,
                     embedder: Embedder | None = None, index: DocumentIndex | None = None) -> dict[str, int]:
    documents_dir = Path(documents_dir)
    index = index or load_index(documents_dir)
    prov = provenance(index.pack)
    graph.delete_by_actor(prov.actor)
    mentions = _mentions(graph)
    view = graph.view(as_of=FAR_FUTURE)
    counts = {"documents": 0, "chunks": 0, "edges": 0, "spare_parts": 0}

    def edge(src: str, dst: str, t: EdgeType, **props) -> None:
        graph.add_edge(Edge(src=src, dst=dst, type=t, props=props, provenance=prov))
        counts["edges"] += 1

    ids = {e.id for e in index.documents}
    for e in index.documents:
        missing = [d for d in e.describes if view.get_node(d) is None]
        if missing:
            raise ValueError(f"{e.id} describes unknown nodes {missing}: ingest the registry first")
        if e.supersedes and e.supersedes not in ids:
            raise ValueError(f"{e.id} supersedes {e.supersedes}, which is not in the index")
        path = documents_dir / e.file
        graph.upsert_node(Node(id=e.id, type=NodeType.DOCUMENT, provenance=prov, props={
            "doc_type": e.doc_type, "title": e.title, "revision": e.revision, "doc_date": e.doc_date.isoformat(),
            "author": e.author, "status": e.status.value, "uri": _uri(path),
            "attributes": {"attachments": [_uri(documents_dir / a) for a in e.attachments]}}))
        counts["documents"] += 1
    for e in index.documents:
        for d in e.describes:
            edge(e.id, d, EdgeType.DESCRIBES)
        if e.supersedes:
            edge(e.id, e.supersedes, EdgeType.SUPERSEDES)
        plant = parse_id(e.id)[1]
        tokens = mentions.get(plant, {}) if plant else {k: v for p in mentions.values() for k, v in p.items()}
        chunks = make_chunks((documents_dir / e.file).read_text(), e.describes, tokens)
        counts["chunks"] += replace_chunks(conn, e.id, e.title, chunks, embedder)

    for sp in index.spare_parts:
        with (documents_dir / sp.file).open() as f:
            for r in csv.DictReader(f):
                graph.upsert_node(Node(id=r["part_id"], type=NodeType.SPARE_PART, provenance=prov, props={
                    "name": r["name"], "stock": int(r["stock"]), "lead_time_days": int(r["lead_time_days"]),
                    "unit_cost": float(r["unit_cost"]),
                    "attributes": {"equipment_class": r["equipment_class"], "min_stock": int(r["min_stock"]),
                                   "currency": r["currency"]}}))
                counts["spare_parts"] += 1
                for target in filter(None, r["fits"].split(";")):
                    if view.get_node(target) is None:
                        raise ValueError(f"spare part {r['part_id']} fits unknown node {target}")
                    edge(r["part_id"], target, EdgeType.FITS)
    return counts


def main() -> None:
    from knowledge.graph import PostgresGraph
    from shared.db import connect, migrate
    from shared.packs import load_pack

    pack = load_pack(sys.argv[1])
    with connect() as conn:
        migrate(conn)
        print(ingest_documents(PostgresGraph(conn), conn, pack.root / "documents"))


if __name__ == "__main__":
    main()
