"""Implementations of the agent tools. Functions of a `ToolContext`: they read only through the clock-capped
time-series reader and a session-bound graph view (document chunks only for documents that view shows), and
write only cases (no approval) and proposals (through `agents.approvals`)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

import psycopg

from agents.tools.spec import (AlertSummary, ExplainedBy, FindAlertsInput, FindAlertsOutput, FindProposalsInput,
                               FindProposalsOutput, FindShiftLogsInput, FindShiftLogsOutput, FindWorkOrdersInput,
                               FindWorkOrdersOutput, GetProcedureInput, GetProcedureOutput, OpenCaseInput,
                               OpenCaseOutput, ProcedureSection, ProposalSummary, ProposeScheduleChangeInput,
                               ProposeSetpointChangeInput, ProposeWorkOrderInput, SearchDocumentsInput,
                               SearchDocumentsOutput, ShiftLogEntry, SubgraphInput, SubgraphOutput, TagHistoryInput,
                               TagHistoryOutput, WorkOrderSummary)
from knowledge.graph import PostgresGraph
from shared.data.timeseries import TimeSeriesReader
from shared.schema import Edge, EdgeType, Node, NodeType, parse_id, series_key_of_tag_id
from shared.schema.nodes import ProposalKind


@dataclass
class ToolContext:
    conn: psycopg.Connection
    session_id: str

    @property
    def reader(self) -> TimeSeriesReader:
        return TimeSeriesReader(self.conn, session_id=self.session_id)

    @property
    def view(self):
        return PostgresGraph(self.conn).view(session_id=self.session_id)


class ToolError(ValueError):
    """Shown to the model as an error result."""


def get_tag_history(ctx: ToolContext, inp: TagHistoryInput) -> TagHistoryOutput:
    tag = ctx.view.get_node(inp.tag_id)
    if tag is None or tag.type is not NodeType.TAG:
        raise ToolError(f"no tag {inp.tag_id!r}; tag ids look like tag:<PLANT>:<TAG>")
    r = ctx.reader
    now = r.now()
    end = _aware(inp.end, now) if inp.end is not None else now
    if end > now:
        end = now
    start = _aware(inp.start, now) if inp.start is not None else now - timedelta(hours=inp.hours_back)
    if start > end:
        start = end
    df = r.query(series_key_of_tag_id(inp.tag_id), start=start, end=end,
                 resample=f"{inp.resample_minutes}min")
    pts = [(t.to_pydatetime(), round(float(v), 4)) for t, v in zip(df.timestamp, df.value)]
    vals = [v for _, v in pts]
    hint = "no data in window"
    if len(vals) >= 2:
        span = (tag.props.get("range_hi") or 0) - (tag.props.get("range_lo") or 0) or (max(vals) - min(vals)) or 1
        change = (vals[-1] - vals[0]) / span * 100
        hint = f"{'up' if change > 0 else 'down'} {abs(change):.1f}% of instrument range over the window"
    return TagHistoryOutput(tag_id=inp.tag_id, description=tag.props["description"], units=tag.props["units"],
                            plant_time=now, points=pts, first=vals[0] if vals else None,
                            last=vals[-1] if vals else None, minimum=min(vals) if vals else None,
                            maximum=max(vals) if vals else None, baseline_hint=hint)


def _aware(t: datetime, ref: datetime) -> datetime:
    return t if t.tzinfo is not None else t.replace(tzinfo=ref.tzinfo)


def get_subgraph(ctx: ToolContext, inp: SubgraphInput) -> SubgraphOutput:
    try:
        types = [NodeType(t) for t in inp.node_types] if inp.node_types else None
    except ValueError as e:
        raise ToolError(f"unknown node type; valid: {[t.value for t in NodeType]}") from e
    sub = ctx.view.get_subgraph(inp.node_id, inp.depth, types)
    if not sub.nodes:
        raise ToolError(f"no node {inp.node_id!r}")
    return SubgraphOutput(
        nodes=[{"id": n.id, "type": n.type.value, **{k: v for k, v in n.props.items() if v not in (None, [], {})},
                "source": n.provenance.source.value, "confidence": n.provenance.confidence,
                **({"time": n.event_time.isoformat()} if n.event_time else {})} for n in sub.nodes],
        edges=[{"src": e.src, "type": e.type.value, "dst": e.dst, **e.props} for e in sub.edges])


def find_alerts(ctx: ToolContext, inp: FindAlertsInput) -> FindAlertsOutput:
    view = ctx.view
    now = view.as_of()
    since = now - timedelta(hours=inp.hours_back)
    alerts = [a for a in view.find_nodes(NodeType.ALERT, limit=10000) if a.event_time >= since]
    out = []
    for a in sorted(alerts, key=lambda n: n.event_time, reverse=True):
        nb = view.neighbors(a.id, direction="out")
        eq = next((n.id for e, n in nb if e.type is EdgeType.RAISED_FOR), None)
        if inp.equipment_id and eq != inp.equipment_id:
            continue
        if inp.plant and (eq is None or parse_id(eq)[1] != inp.plant):
            continue
        out.append(AlertSummary(
            alert_id=a.id, time=a.event_time, severity=a.props["severity"], message=a.props["message"],
            equipment_id=eq,
            tags=[{"tag_id": n.id, "direction": e.props.get("direction")} for e, n in nb
                  if e.type is EdgeType.FIRED_ON],
            suggested_failure_modes=[{"failure_mode_id": n.id, "name": n.props["name"],
                                      "confidence": e.props.get("confidence")}
                                     for e, n in nb if e.type is EdgeType.SUGGESTS],
            case_id=next((n.id for e, n in nb if e.type is EdgeType.OPENED), None),
            cleared_at=datetime.fromisoformat(a.props["cleared_at"]) if a.props.get("cleared_at") else None,
            confidence=a.provenance.confidence,
            category=a.props.get("category", "process"), explanation=a.props.get("explanation"),
            explained_by=[ExplainedBy(target_id=n.id, kind=e.props.get("kind", ""),
                                      lag_minutes=e.props.get("lag_minutes"),
                                      event_time=e.props.get("event_time"),
                                      previous=e.props.get("previous"), value=e.props.get("value"))
                          for e, n in nb if e.type is EdgeType.EXPLAINED_BY]))
        if len(out) >= inp.limit:
            break
    return FindAlertsOutput(plant_time=now, alerts=out)


# ---------------------------------------------------------------- documents

def search_documents(ctx: ToolContext, inp: SearchDocumentsInput) -> SearchDocumentsOutput:
    from knowledge.search import search_documents as _search
    hits = _search(ctx.conn, ctx.view, inp.query, k=inp.k, node_ids=inp.node_ids, doc_types=inp.doc_types,
                   include_superseded=inp.include_superseded)
    return SearchDocumentsOutput(hits=hits)


def _section_text(ctx: ToolContext, doc_id: str, section: str) -> str:
    rows = ctx.conn.execute("SELECT text FROM chunks WHERE doc_id = %s AND section = %s ORDER BY seq",
                            (doc_id, section)).fetchall()
    return "\n\n".join(r["text"] for r in rows)


def get_procedure(ctx: ToolContext, inp: GetProcedureInput) -> GetProcedureOutput:
    """Procedure sections for a task: SOP chunks ranked by search, expanded to their whole section. Chunks are read
    only for documents the session's view shows (search already applies the view)."""
    from knowledge.search import search_documents as _search
    node_ids = None
    if inp.node_id:
        node = ctx.view.get_node(inp.node_id)
        if node is None:
            raise ToolError(f"no node {inp.node_id!r}")
        # SOPs describe units more often than single equipment: widen to the containing unit.
        node_ids = [inp.node_id] + [n.id for _, n in ctx.view.neighbors(inp.node_id, [EdgeType.CONTAINS], "in")]
    hits = _search(ctx.conn, ctx.view, inp.task, k=6, node_ids=node_ids, doc_types=["sop"],
                   include_superseded=False)
    if not hits and node_ids:
        hits = _search(ctx.conn, ctx.view, inp.task, k=6, doc_types=["sop"], include_superseded=False)
    out, seen = [], set()
    for h in hits:
        if (h.doc_id, h.section) in seen:
            continue
        seen.add((h.doc_id, h.section))
        out.append(ProcedureSection(doc_id=h.doc_id, title=h.title, revision=h.revision, status=h.status,
                                    section=h.section, text=_section_text(ctx, h.doc_id, h.section) or h.text))
        if len(out) == 3:
            break
    return GetProcedureOutput(sections=out)


def find_shift_logs(ctx: ToolContext, inp: FindShiftLogsInput) -> FindShiftLogsOutput:
    view = ctx.view
    now = view.as_of()
    since = now - timedelta(hours=inp.hours_back)
    docs = [d for d in view.find_nodes(NodeType.DOCUMENT, plant=inp.plant, props={"doc_type": "shift_log"},
                                       limit=100000)
            if d.event_time is None or d.event_time >= since]
    docs.sort(key=lambda d: d.event_time or since, reverse=True)
    out = []
    for d in docs:
        rows = ctx.conn.execute("SELECT text, node_ids FROM chunks WHERE doc_id = %s ORDER BY seq", (d.id,)).fetchall()
        if inp.node_id and not any(inp.node_id in r["node_ids"] for r in rows):
            continue
        out.append(ShiftLogEntry(doc_id=d.id, time=d.event_time, title=d.props["title"],
                                 text="\n\n".join(r["text"] for r in rows)))
        if len(out) >= inp.limit:
            break
    return FindShiftLogsOutput(plant_time=now, entries=out)


# ---------------------------------------------------------------- work orders and cases

def _work_order_summary(view, wo) -> WorkOrderSummary:
    out_nb = view.neighbors(wo.id, direction="out")
    in_nb = view.neighbors(wo.id, [EdgeType.SPAWNED], "in")
    p = wo.props
    return WorkOrderSummary(
        work_order_id=wo.id, opened=wo.event_time, title=p["title"], status=p["status"], priority=p["priority"],
        description=p.get("description"), finding=p.get("finding"), cost=p.get("cost"),
        closed_at=datetime.fromisoformat(p["closed_at"]) if p.get("closed_at") else None,
        targets=[n.id for e, n in out_nb if e.type is EdgeType.TARGETS],
        case_id=next((n.id for _, n in in_nb), None),
        found_failure_modes=[n.id for e, n in out_nb if e.type is EdgeType.FOUND],
        parts_used=[{"part_id": n.id, "name": n.props.get("name"), "quantity": e.props.get("quantity")}
                    for e, n in out_nb if e.type is EdgeType.USED],
        source=wo.provenance.source.value)


def find_work_orders(ctx: ToolContext, inp: FindWorkOrdersInput) -> FindWorkOrdersOutput:
    view = ctx.view
    now = view.as_of()
    since = now - timedelta(days=inp.days_back)
    if inp.equipment_id:
        eq = view.get_node(inp.equipment_id)
        if eq is None:
            raise ToolError(f"no equipment {inp.equipment_id!r}")
        assets = {eq.id} | {n.id for _, n in view.neighbors(eq.id, [EdgeType.CONTAINS], "out")
                            if n.type is NodeType.COMPONENT}
        wos = {n.id: n for a in assets for _, n in view.neighbors(a, [EdgeType.TARGETS], "in")}.values()
    elif inp.case_id:
        wos = [n for _, n in view.neighbors(inp.case_id, [EdgeType.SPAWNED], "out")]
    else:
        wos = view.find_nodes(NodeType.WORK_ORDER, limit=100000)
    out = []
    for wo in sorted(wos, key=lambda n: n.event_time, reverse=True):
        if wo.event_time < since or (inp.status and wo.props["status"] != inp.status):
            continue
        s = _work_order_summary(view, wo)
        if inp.case_id and s.case_id != inp.case_id:
            continue
        out.append(s)
        if len(out) >= inp.limit:
            break
    return FindWorkOrdersOutput(plant_time=now, work_orders=out)


def open_case(ctx: ToolContext, inp: OpenCaseInput, agent: str) -> OpenCaseOutput:
    """An agent opens a case (no approval needed): shared, stamped source=agent with its confidence."""
    from shared.provenance import from_agent
    g = PostgresGraph(ctx.conn)
    view = g.view(session_id=ctx.session_id)
    now = view.as_of()
    eq = view.get_node(inp.equipment_id)
    if eq is None or eq.type not in (NodeType.EQUIPMENT, NodeType.COMPONENT):
        raise ToolError(f"no equipment {inp.equipment_id!r}")
    for fid in inp.failure_mode_ids:
        if (n := view.get_node(fid)) is None or n.type is not NodeType.FAILURE_MODE:
            raise ToolError(f"no failure mode {fid!r}")
    for aid in inp.alert_ids:
        if (n := view.get_node(aid)) is None or n.type is not NodeType.ALERT:
            raise ToolError(f"no alert {aid!r} at this plant time")
    prov = from_agent(agent, inp.confidence, method="investigation")
    cid = g.next_record_id(NodeType.CASE)
    with ctx.conn.transaction():
        g.upsert_node(Node(id=cid, type=NodeType.CASE, event_time=now, provenance=prov,
                           props={"title": inp.title, "summary": inp.summary, "status": "investigating"}))
        g.add_edge(Edge(src=cid, dst=eq.id, type=EdgeType.CONCERNS, provenance=prov))
        for fid in inp.failure_mode_ids:
            g.add_edge(Edge(src=cid, dst=fid, type=EdgeType.SUSPECTS, props={"confidence": inp.confidence},
                            provenance=prov))
        for aid in inp.alert_ids:
            g.add_edge(Edge(src=aid, dst=cid, type=EdgeType.OPENED, provenance=prov))
    return OpenCaseOutput(case_id=cid, plant_time=now)


# ---------------------------------------------------------------- proposals

def proposal_summary(view, p) -> ProposalSummary:
    pr = p.props
    case = next((n.id for _, n in view.neighbors(p.id, [EdgeType.PROPOSED_FOR], "out")), None)
    wo = next((n.id for _, n in view.neighbors(p.id, [EdgeType.RESULTED_IN], "out")), None)
    t = lambda k: datetime.fromisoformat(pr[k]) if pr.get(k) else None    # noqa: E731
    return ProposalSummary(proposal_id=p.id, kind=pr["kind"], title=pr["title"], reason=pr["reason"],
                           status=pr["status"], payload=pr.get("payload", {}), estimated_cost=pr.get("estimated_cost"),
                           requested_by=pr.get("requested_by"), created=p.event_time, expires_at=t("expires_at"),
                           decided_by=pr.get("decided_by"), decided_at=t("decided_at"), case_id=case,
                           work_order_id=wo, applied_at=t("applied_at"),
                           plant_note=pr.get("attributes", {}).get("log") if pr["status"] in ("approved", "applied")
                           else None)


def _propose(ctx: ToolContext, agent: str, requested_by: str | None, confidence: float, **kw) -> ProposalSummary:
    from agents import approvals
    from shared.provenance import from_agent
    try:
        node = approvals.create(ctx.conn, ctx.session_id, provenance=from_agent(agent, confidence, method="proposal"),
                                requested_by=requested_by or f"agent:{agent}", **kw)
    except approvals.ApprovalError as e:
        raise ToolError(str(e)) from e
    return proposal_summary(ctx.view, node)


def propose_work_order(ctx: ToolContext, inp: ProposeWorkOrderInput, agent: str,
                       requested_by: str | None = None) -> ProposalSummary:
    return _propose(ctx, agent, requested_by, 0.8, kind=ProposalKind.WORK_ORDER, title=inp.title, reason=inp.reason,
                    payload={"equipment_id": inp.equipment_id, "description": inp.description,
                             "priority": inp.priority.value},
                    estimated_cost=inp.estimated_cost, case_id=inp.case_id)


def propose_setpoint_change(ctx: ToolContext, inp: ProposeSetpointChangeInput, agent: str,
                            requested_by: str | None = None) -> ProposalSummary:
    return _propose(ctx, agent, requested_by, 0.7, kind=ProposalKind.SETPOINT_CHANGE,
                    title=f"Change {inp.tag_id} to {inp.value:g}", reason=inp.reason,
                    payload={"tag_id": inp.tag_id, "value": inp.value},
                    estimated_cost=inp.estimated_cost, case_id=inp.case_id)


def propose_schedule_change(ctx: ToolContext, inp: ProposeScheduleChangeInput, agent: str,
                            requested_by: str | None = None) -> ProposalSummary:
    return _propose(ctx, agent, requested_by, 0.7, kind=ProposalKind.SCHEDULE_CHANGE, title=inp.title,
                    reason=inp.reason, payload={"change": inp.change}, estimated_cost=inp.estimated_cost,
                    case_id=inp.case_id)


def find_proposals(ctx: ToolContext, inp: FindProposalsInput) -> FindProposalsOutput:
    from agents import approvals
    approvals.expire_due(ctx.conn)
    view = ctx.view
    ps = sorted(view.find_nodes(NodeType.PROPOSAL, limit=100000), key=lambda n: n.event_time, reverse=True)
    out = [proposal_summary(view, p) for p in ps if not inp.status or p.props["status"] == inp.status]
    return FindProposalsOutput(plant_time=view.as_of(), proposals=out[:inp.limit])
