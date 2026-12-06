"""Document search for agents: hybrid of vector similarity and full-text match, fused by reciprocal rank.

Results respect the reader's view of the graph: a chunk is returned only if its document node is visible to the
view (shared or the view's session, and not dated after its clock). Agents wrap `search_documents` as a tool.
"""
from __future__ import annotations

import re
from typing import Sequence

import psycopg
from pydantic import BaseModel, ConfigDict, Field

from knowledge.chunking import Embedder, default_embedder, to_vector
from knowledge.graph import GraphView
from shared.schema import NodeType

RRF_K = 60
FTS_WEIGHT = 0.5


class DocumentHit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doc_id: str
    title: str
    doc_type: str
    revision: str | None
    status: str = Field(description="current or superseded: prefer current revisions, flag conflicts")
    doc_date: str | None
    uri: str | None
    section: str = Field(description="Heading path inside the document, for citation")
    text: str
    node_ids: list[str] = Field(description="Assets and tags the chunk covers")
    score: float


def _fts_query(query: str) -> str:
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9.\-]*", query)
    return " or ".join(words)


def search_documents(conn: psycopg.Connection, view: GraphView, query: str, *, k: int = 5,
                     node_ids: Sequence[str] | None = None, doc_types: Sequence[str] | None = None,
                     include_superseded: bool = True, embedder: Embedder | None = None,
                     candidates: int = 60) -> list[DocumentHit]:
    """Best `k` chunks for `query`. `node_ids` keeps chunks linked to any of those nodes (e.g. an equipment id);
    `doc_types` keeps those document types (manual, sop, pid, business_data, ...)."""
    embedder = embedder or default_embedder()
    where, args = "", []
    if node_ids:
        where = "WHERE c.node_ids && %s::text[]"
        args.append(list(node_ids))
    # HNSW returns at most ef_search rows before the WHERE filter (default 40): widen it and let pgvector keep
    # scanning until the filter is satisfied, so every search gets `candidates` true nearest chunks.
    with conn.transaction():
        conn.execute(f"SET LOCAL hnsw.ef_search = {max(int(candidates), 40)}")
        conn.execute("SET LOCAL hnsw.iterative_scan = strict_order")
        vec_rows = conn.execute(
            f"SELECT c.id FROM chunks c {where} ORDER BY c.embedding <=> %s::vector LIMIT %s",
            (*args, to_vector(embedder.embed_query(query)), candidates)).fetchall()
    fts = _fts_query(query)
    fts_rows = conn.execute(
        f"SELECT c.id FROM chunks c {where + (' AND' if where else 'WHERE')} "
        "to_tsvector('english', c.section || ' ' || c.text) @@ websearch_to_tsquery('english', %s) "
        "ORDER BY ts_rank_cd(to_tsvector('english', c.section || ' ' || c.text), "
        "websearch_to_tsquery('english', %s)) DESC LIMIT %s",
        (*args, fts, fts, candidates)).fetchall() if fts else []
    score: dict[int, float] = {}
    for rows, weight in ((vec_rows, 1.0), (fts_rows, FTS_WEIGHT)):
        for rank, r in enumerate(rows):
            score[r["id"]] = score.get(r["id"], 0.0) + weight / (RRF_K + rank + 1)
    if not score:
        return []
    ranked = sorted(score, key=score.get, reverse=True)
    rows = {r["id"]: r for r in conn.execute(
        "SELECT id, doc_id, section, text, node_ids FROM chunks WHERE id = ANY(%s)", (ranked,)).fetchall()}
    docs: dict[str, object] = {}
    hits: list[DocumentHit] = []
    for cid in ranked:
        r = rows[cid]
        if r["doc_id"] not in docs:
            docs[r["doc_id"]] = view.get_node(r["doc_id"])
        doc = docs[r["doc_id"]]
        if doc is None or doc.type is not NodeType.DOCUMENT:
            continue
        p = doc.props
        if doc_types and p["doc_type"] not in doc_types:
            continue
        if not include_superseded and p.get("status") == "superseded":
            continue
        hits.append(DocumentHit(doc_id=doc.id, title=p["title"], doc_type=p["doc_type"], revision=p.get("revision"),
                                status=p.get("status", "current"), doc_date=p.get("doc_date"), uri=p.get("uri"),
                                section=r["section"], text=r["text"], node_ids=list(r["node_ids"]),
                                score=round(score[cid], 5)))
        if len(hits) == k:
            break
    return hits
