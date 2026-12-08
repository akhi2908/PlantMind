"""Write planned records into the graph and document search (shared records, no session).

Per work order: a work order node (`wo:WO-…`, event_time = raised) with `spawned` from its case and `targets` to the
equipment; a request document (`doc:<PLANT>:WO-…@A`, dated when raised) and, once closed, a completion report
(`doc:<PLANT>:WO-…-CR@A`, dated when closed) holding the technician's findings, hours and cost. Per shift: a shift
log document (`doc:<PLANT>:LOG-<yyyymmdd>-<SHIFT>@A`, dated at the end of the shift). Documents are chunked and
embedded like every other document, and the clock reveals each one at its date.

The findings and cost live in the completion report, not on the work order node: the graph view masks a future
`closed_at` but not other props, so a finding on the node would show before the job was done.

Incremental: records already written are kept; a work order whose case has closed since is closed and gets its
report. `rebuild` deletes everything this writer wrote first.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import psycopg

from docgen.events.config import Records
from docgen.events.plan import RecordPlan, ShiftPlan, WorkOrderPlan
from docgen.events.prompts import clock
from knowledge.chunking import Embedder, make_chunks, replace_chunks
from knowledge.graph import Graph
from shared.env import ROOT
from shared.provenance import Provenance, Source
from shared.schema import Edge, EdgeType, Node, NodeType, parse_id
from shared.schema.ids import make_id

FAR_FUTURE = datetime(9999, 1, 1, tzinfo=timezone.utc)
MENTION_TYPES = (NodeType.EQUIPMENT, NodeType.TAG, NodeType.COMPONENT)
QUIET = ("## Summary\nSteady operation all shift. No setpoint or mode changes, no alarms.\n\n"
         "## Operator actions\nNone.\n\n## Alarms and abnormal readings\nNone.\n\n## Maintenance\nNone.\n\n"
         "## Handover\nRounds completed, nothing outstanding.\n")


def provenance(pack: str) -> Provenance:
    """Work orders and logs stand for the site's own CMMS and shift log records."""
    return Provenance(source=Source.HUMAN, confidence=1.0, actor=f"records:{pack}", method="event-driven records v1")


def _ts(t: datetime) -> str:
    return t.strftime("%Y-%m-%d %H:%M UTC")


def _uri(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _header(rows: list[tuple[str, str]]) -> str:
    return "| | |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in rows) + "\n\n"


class _Writer:
    def __init__(self, conn, graph: Graph, rec: Records, embedder: Embedder | None):
        self.conn, self.graph, self.rec, self.embedder = conn, graph, rec, embedder
        self.prov = provenance(rec.pack.name)
        self.view = graph.view(as_of=FAR_FUTURE)
        self.counts = {"work_orders": 0, "work_orders_closed": 0, "documents": 0, "chunks": 0, "kept": 0,
                       "missing_bodies": 0}
        self.mentions: dict[str, dict[str, str]] = {}
        for t in MENTION_TYPES:
            for n in self.view.find_nodes(t, limit=100000):
                _, plant, local = parse_id(n.id)
                self.mentions.setdefault(plant, {})[local] = n.id

    def body(self, plant: str, key: str) -> str | None:
        p = self.rec.raw_path(plant, key)
        if not p.exists():
            self.counts["missing_bodies"] += 1
            return None
        return p.read_text()

    def edge(self, src: str, dst: str, t: EdgeType) -> None:
        self.graph.add_edge(Edge(src=src, dst=dst, type=t, provenance=self.prov))

    def document(self, doc_id: str, *, doc_type: str, title: str, when: datetime, author: str, text: str,
                 describes: list[str], raw: Path | None, attributes: dict) -> None:
        self.graph.upsert_node(Node(id=doc_id, type=NodeType.DOCUMENT, event_time=when, provenance=self.prov, props={
            "doc_type": doc_type, "title": title, "revision": "A", "doc_date": when.date().isoformat(),
            "author": author, "status": "current", "uri": _uri(raw) if raw else None, "attributes": attributes}))
        for d in describes:
            self.edge(doc_id, d, EdgeType.DESCRIBES)
        plant = parse_id(doc_id)[1]
        chunks = make_chunks(text, describes, self.mentions.get(plant, {}))
        self.counts["chunks"] += replace_chunks(self.conn, doc_id, title, chunks, self.embedder)
        self.counts["documents"] += 1

    # ------------------------------------------------------------ work orders

    def work_order(self, w: WorkOrderPlan) -> None:
        request = self.body(w.plant, w.request_key)
        if request is None:
            return
        report = self.body(w.plant, w.report_key) if w.closed_at is not None else None
        closed = report is not None
        found = self.view.find_nodes(NodeType.WORK_ORDER, props={"attributes": {"key": w.key}}, limit=1)
        old = found[0] if found else None
        if old is not None and (old.props.get("closed_at") is not None or not closed):
            self.counts["kept"] += 1
            return
        wo_id = old.id if old else self.graph.next_record_id(NodeType.WORK_ORDER)
        number = parse_id(wo_id)[2]
        req_id = make_id(NodeType.DOCUMENT, f"{number}@A", w.plant)
        c = w.case
        self.graph.upsert_node(Node(id=wo_id, type=NodeType.WORK_ORDER, event_time=w.raised_at, provenance=self.prov,
                                    props={"title": w.title, "status": "closed" if closed else "in_progress",
                                           "priority": w.priority, "closed_at": w.closed_at if closed else None,
                                           "description": f"Raised from condition monitoring case {parse_id(c.id)[2]}"
                                                          f" (suspected {c.failure_mode or 'abnormal readings'}). "
                                                          f"Request: {req_id}.",
                                           "attributes": {"key": w.key, "craft": w.craft, "case": c.id,
                                                          "request_doc": req_id}}))
        self.edge(c.id, wo_id, EdgeType.SPAWNED)
        self.edge(wo_id, w.equipment.id, EdgeType.TARGETS)
        self.counts["work_orders"] += 1
        meta = [("Work order", number), ("Plant", w.plant), ("Equipment", f"{w.equipment.local} {w.equipment.name}"),
                ("Priority", w.priority), ("Craft", w.craft), ("Raised", _ts(w.raised_at)),
                ("Case", parse_id(c.id)[2])]
        if old is None:
            title = f"{number} {w.title}"
            self.document(req_id, doc_type="work_order", title=title, when=w.raised_at,
                          author=self.rec.config.roles.get("planner", "Maintenance planner"),
                          text=f"# Work order {title}\n\n" + _header(meta) + request,
                          describes=[w.equipment.id], raw=self.rec.raw_path(w.plant, w.request_key),
                          attributes={"work_order": wo_id, "case": c.id})
        if closed:
            outcome = {"repair": "Repaired", "no_fault_found": "No fault found"}[w.outcome]
            title = f"{number} completion report: {w.equipment.local} {w.equipment.name}"
            rows = meta + [("Closed", _ts(w.closed_at)), ("Outcome", outcome), ("Technician hours", f"{w.hours:g}"),
                           ("Cost", f"USD {w.cost:,.0f}")]
            self.document(make_id(NodeType.DOCUMENT, f"{number}-CR@A", w.plant), doc_type="work_order_report",
                          title=title, when=w.closed_at, author=f"{w.craft} technician",
                          text=f"# Work order {title}\n\n" + _header(rows) + report, describes=[w.equipment.id],
                          raw=self.rec.raw_path(w.plant, w.report_key),
                          attributes={"work_order": wo_id, "case": c.id, "outcome": w.outcome, "hours": w.hours,
                                      "cost": w.cost})
            self.counts["work_orders_closed"] += 1

    # ------------------------------------------------------------ shift logs

    def shift_log(self, s: ShiftPlan) -> None:
        doc_id = make_id(NodeType.DOCUMENT, f"LOG-{s.start:%Y%m%d}-{s.name.upper()}@A", s.plant)
        if self.view.get_node(doc_id) is not None:
            self.counts["kept"] += 1
            return
        body = QUIET if s.quiet else self.body(s.plant, s.key)
        if body is None:
            return
        name = self.rec.plant_name(s.plant)
        title = f"{name} shift log, {s.start:%Y-%m-%d} {s.name.lower()} shift"
        rows = [("Plant", s.plant), ("Shift", f"{s.name}, {clock(s.start)} to {clock(s.end)}"), ("Crew", s.crew),
                ("From", _ts(s.start)), ("To", _ts(s.end))]
        self.document(doc_id, doc_type="shift_log", title=title, when=s.end,
                      author=f"{self.rec.config.roles.get('supervisor', 'Shift supervisor')}, crew {s.crew}",
                      text=f"# {title}\n\n" + _header(rows) + body, describes=[make_id(NodeType.PLANT, s.plant)],
                      raw=None if s.quiet else self.rec.raw_path(s.plant, s.key),
                      attributes={"shift": s.name, "crew": s.crew, "quiet": s.quiet, "key": s.key})


def write_records(conn: psycopg.Connection, graph: Graph, rec: Records, rp: RecordPlan,
                  embedder: Embedder | None = None, rebuild: bool = False) -> dict[str, int]:
    if rebuild:
        graph.delete_by_actor(provenance(rec.pack.name).actor)
    w = _Writer(conn, graph, rec, embedder)
    for wo in rp.work_orders:
        w.work_order(wo)
    for s in rp.shifts:
        w.shift_log(s)
    return w.counts
