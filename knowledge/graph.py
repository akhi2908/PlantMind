"""The one graph interface (design rule 7). Backend today: Postgres `nodes` and `edges` tables.

Writes take schema models (`Node`, `Edge`), so provenance is always present. Reads go through a `GraphView`
bound to a session (sees shared records plus that session's own, up to the session's clock) or to an
explicit `as_of` time with no session (shared records only, e.g. analytics). Records whose event_time is
after the cap are invisible, like time-series points.

Callers use `Graph` / `GraphView`; nothing outside this module writes SQL against nodes or edges.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Iterable, Protocol

import psycopg
from psycopg.types.json import Jsonb

from shared.data import clock
from shared.provenance import Provenance, Source
from shared.schema import Edge, EdgeType, Node, NodeType, record_id

_SEQ = {NodeType.ALERT: "seq_alert", NodeType.CASE: "seq_case", NodeType.WORK_ORDER: "seq_work_order",
        NodeType.PROPOSAL: "seq_proposal"}


@dataclass
class Subgraph:
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)

    def to_json(self) -> dict[str, Any]:
        return {"nodes": [n.model_dump(mode="json") for n in self.nodes],
                "edges": [e.model_dump(mode="json") for e in self.edges]}


class GraphView(Protocol):
    session_id: str | None

    def as_of(self) -> datetime: ...
    def get_node(self, node_id: str) -> Node | None: ...
    def find_nodes(self, node_type: NodeType, plant: str | None = None,
                   props: dict[str, Any] | None = None, limit: int = 500) -> list[Node]: ...
    def neighbors(self, node_id: str, edge_types: Iterable[EdgeType] | None = None,
                  direction: str = "both") -> list[tuple[Edge, Node]]: ...
    def get_subgraph(self, node_id: str, depth: int = 1,
                     node_types: Iterable[NodeType] | None = None) -> Subgraph: ...


class Graph(Protocol):
    def upsert_node(self, node: Node) -> None: ...
    def add_edge(self, edge: Edge) -> None: ...
    def delete_by_actor(self, actor: str) -> int: ...
    def next_record_id(self, node_type: NodeType) -> str: ...
    def view(self, *, session_id: str | None = None, as_of: datetime | None = None) -> GraphView: ...


# ---------------------------------------------------------------- Postgres backend

# Time-valued props that may lie in the future of a reader's cap (a record written once for the whole run).
# The view hides them, and the status they imply, until the cap passes them.
_FUTURE_PROPS = ("cleared_at", "closed_at", "decided_at", "applied_at")
_STATUS_BEFORE_CLOSE = {NodeType.CASE: "open", NodeType.WORK_ORDER: "in_progress", NodeType.PROPOSAL: "pending"}
# Results written when a record closes: hidden while its closed_at lies after the reader's cap, because a record
# updated in place on closure would otherwise show them to anyone replaying an earlier time. A record with no
# closed_at is shown as it stands (e.g. an open work order's estimated cost).
_RESULT_PROPS = {NodeType.WORK_ORDER: ("finding", "cost")}
# Edges that state such results (from the closing record): hidden on the same rule.
_RESULT_EDGES = (EdgeType.FOUND,)


def _closes_later(props: dict, cap: datetime) -> bool:
    v = props.get("closed_at")
    return v is not None and (datetime.fromisoformat(v) if isinstance(v, str) else v) > cap


def _mask_future(node: Node, cap: datetime) -> Node:
    props = dict(node.props)
    changed = False
    if node.type in _RESULT_PROPS and _closes_later(props, cap):
        for k in _RESULT_PROPS[node.type]:
            if props.get(k) is not None:
                props[k] = None
                changed = True
    for k in _FUTURE_PROPS:
        v = props.get(k)
        if v is not None and (datetime.fromisoformat(v) if isinstance(v, str) else v) > cap:
            props[k] = None
            changed = True
            if node.type in _STATUS_BEFORE_CLOSE and k in ("closed_at", "decided_at"):
                props["status"] = _STATUS_BEFORE_CLOSE[node.type]
            elif k == "applied_at" and props.get("decided_at") is not None:
                props["status"] = "approved"           # decided before the cap, applied after it
    attrs = props.get("attributes") or {}
    handled = attrs.get("handled_at")                  # the plant's handling of an approved change (live mode)
    if handled and datetime.fromisoformat(handled) > cap:
        props["attributes"] = {k: v for k, v in attrs.items()
                               if k not in ("plant", "handled_at", "plant_reason", "applied", "log")}
        changed = True
    return node.model_copy(update={"props": props}) if changed else node


def _row_to_node(r: dict) -> Node:
    return Node.model_construct(
        id=r["id"], type=NodeType(r["type"]), props=r["props"], session_id=r["session_id"],
        event_time=r["event_time"],
        provenance=Provenance.model_construct(source=Source(r["source"]), confidence=r["confidence"], actor=r["actor"],
                                              method=r["method"], recorded_at=r["recorded_at"]))


def _row_to_edge(r: dict) -> Edge:
    return Edge.model_construct(
        src=r["src"], dst=r["dst"], type=EdgeType(r["type"]), props=r["props"], session_id=r["session_id"],
        provenance=Provenance.model_construct(source=Source(r["source"]), confidence=r["confidence"], actor=r["actor"],
                                              method=r["method"], recorded_at=r["recorded_at"]))


class PostgresGraph:
    def __init__(self, conn: psycopg.Connection):
        self.conn = conn

    def upsert_node(self, node: Node) -> None:
        if not isinstance(node, Node):
            raise TypeError("upsert_node takes a shared.schema.Node")
        p = node.provenance
        self.conn.execute(
            "INSERT INTO nodes (id, type, props, session_id, event_time, source, confidence, actor, method, "
            "recorded_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
            "ON CONFLICT (id) DO UPDATE SET props = EXCLUDED.props, event_time = EXCLUDED.event_time, "
            "source = EXCLUDED.source, confidence = EXCLUDED.confidence, actor = EXCLUDED.actor, "
            "method = EXCLUDED.method, recorded_at = EXCLUDED.recorded_at "
            "WHERE nodes.type = EXCLUDED.type AND nodes.session_id IS NOT DISTINCT FROM EXCLUDED.session_id",
            (node.id, node.type.value, Jsonb(node.props), node.session_id, node.event_time, p.source.value,
             p.confidence, p.actor, p.method, p.recorded_at))

    def add_edge(self, edge: Edge) -> None:
        if not isinstance(edge, Edge):
            raise TypeError("add_edge takes a shared.schema.Edge")
        p = edge.provenance
        self.conn.execute(
            "INSERT INTO edges (src, dst, type, props, session_id, source, confidence, actor, method, recorded_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
            "ON CONFLICT (src, dst, type, coalesce(session_id, '')) DO UPDATE SET props = EXCLUDED.props, "
            "source = EXCLUDED.source, confidence = EXCLUDED.confidence, actor = EXCLUDED.actor, "
            "method = EXCLUDED.method, recorded_at = EXCLUDED.recorded_at",
            (edge.src, edge.dst, edge.type.value, Jsonb(edge.props), edge.session_id, p.source.value,
             p.confidence, p.actor, p.method, p.recorded_at))

    def delete_by_actor(self, actor: str) -> int:
        """Remove shared records written by one actor (e.g. 'analytic:baseline') before it rewrites them."""
        self.conn.execute("DELETE FROM edges WHERE actor = %s AND session_id IS NULL", (actor,))
        return self.conn.execute("DELETE FROM nodes WHERE actor = %s AND session_id IS NULL", (actor,)).rowcount

    def next_record_id(self, node_type: NodeType) -> str:
        n = self.conn.execute(f"SELECT nextval('{_SEQ[node_type]}') AS n").fetchone()["n"]
        return record_id(node_type, n)

    def view(self, *, session_id: str | None = None, as_of: datetime | None = None) -> "PostgresGraphView":
        if (session_id is None) == (as_of is None):
            raise ValueError("give exactly one of session_id or as_of")
        return PostgresGraphView(self.conn, session_id, as_of)


class PostgresGraphView:
    def __init__(self, conn: psycopg.Connection, session_id: str | None, as_of: datetime | None):
        self.conn, self.session_id, self._as_of = conn, session_id, as_of

    def as_of(self) -> datetime:
        return clock.now(self.conn, self.session_id) if self.session_id else self._as_of

    def _visible(self, alias: str) -> tuple[str, tuple]:
        return (f"({alias}.session_id IS NULL OR {alias}.session_id = %s) AND "
                f"({alias}.event_time IS NULL OR {alias}.event_time <= %s)", (self.session_id, self.as_of()))

    def _edge_visible(self, alias: str) -> tuple[str, tuple]:
        """Session scope; result edges hidden while their source record closes after the cap."""
        return (f"({alias}.session_id IS NULL OR {alias}.session_id = %s) AND ({alias}.type <> ALL(%s) OR NOT EXISTS "
                f"(SELECT 1 FROM nodes c WHERE c.id = {alias}.src "
                f"AND (c.props->>'closed_at')::timestamptz > %s))",
                (self.session_id, [t.value for t in _RESULT_EDGES], self.as_of()))

    def get_node(self, node_id: str) -> Node | None:
        vis, params = self._visible("n")
        r = self.conn.execute(f"SELECT * FROM nodes n WHERE n.id = %s AND {vis}", (node_id, *params)).fetchone()
        return _mask_future(_row_to_node(r), params[1]) if r else None

    def find_nodes(self, node_type: NodeType, plant: str | None = None,
                   props: dict[str, Any] | None = None, limit: int = 500) -> list[Node]:
        vis, params = self._visible("n")
        sql = f"SELECT * FROM nodes n WHERE n.type = %s AND {vis}"
        args: list[Any] = [node_type.value, *params]
        if plant:
            sql += " AND split_part(n.id, ':', 2) = %s AND n.id LIKE %s"
            args += [plant, "%:%:%"]
        if props:
            sql += " AND n.props @> %s"
            args.append(Jsonb(props))
        sql += " ORDER BY n.event_time NULLS FIRST, n.id LIMIT %s"
        args.append(limit)
        cap = params[1]
        return [_mask_future(_row_to_node(r), cap) for r in self.conn.execute(sql, args).fetchall()]

    def neighbors(self, node_id: str, edge_types: Iterable[EdgeType] | None = None,
                  direction: str = "both") -> list[tuple[Edge, Node]]:
        if direction not in ("out", "in", "both"):
            raise ValueError("direction is out, in or both")
        nvis, nparams = self._visible("n")
        evis, eparams = self._edge_visible("e")
        types = [t.value for t in edge_types] if edge_types else None
        out: list[tuple[Edge, Node]] = []
        for d, here, there in (("out", "src", "dst"), ("in", "dst", "src")):
            if direction not in (d, "both"):
                continue
            sql = (f"SELECT e.*, row_to_json(n.*) AS node FROM edges e JOIN nodes n ON n.id = e.{there} "
                   f"WHERE e.{here} = %s AND {evis} AND {nvis}" + (" AND e.type = ANY(%s)" if types else "")
                   + " ORDER BY e.type, n.id")
            args = (node_id, *eparams, *nparams, *([types] if types else []))
            for r in self.conn.execute(sql, args).fetchall():
                node_row = r.pop("node")
                for k in ("event_time", "recorded_at"):
                    if node_row.get(k):
                        node_row[k] = datetime.fromisoformat(node_row[k])
                out.append((_row_to_edge(r), _mask_future(_row_to_node(node_row), nparams[1])))
        return out

    def get_subgraph(self, node_id: str, depth: int = 1,
                     node_types: Iterable[NodeType] | None = None) -> Subgraph:
        """Breadth-first neighbourhood of a node, `depth` hops in either direction. With `node_types`, only
        nodes of those types are included and expanded (the start node is always included)."""
        start = self.get_node(node_id)
        if start is None:
            return Subgraph()
        allowed = set(node_types) if node_types else None
        nodes = {start.id: start}
        edges: dict[tuple, Edge] = {}
        frontier = [start.id]
        for _ in range(max(depth, 0)):
            nxt = []
            for nid in frontier:
                for e, n in self.neighbors(nid):
                    if allowed is not None and n.type not in allowed:
                        continue
                    edges[(e.src, e.dst, e.type)] = e
                    if n.id not in nodes:
                        nodes[n.id] = n
                        nxt.append(n.id)
            frontier = nxt
        return Subgraph(list(nodes.values()), list(edges.values()))
