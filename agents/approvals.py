"""Proposals and human approval (contracts-v2). Agents propose work orders, setpoint changes and schedule changes;
a user with the approver role approves or rejects them. Findings and cases need no approval and don't come here.

Rules:
- Proposals are shared plant records (no session_id), so every approver sees them; `requested_by` names the agent
  or the visitor whose chat asked for it.
- A proposal expires `EXPIRY` of plant time after it was made. Expiry is written as a decision by
  `system:expiry` at `expires_at`, so a session replaying an earlier time still sees it pending (the graph view
  hides decisions after the reader's clock) and may still decide it before it expires.
- A setpoint change (kind `setpoint_change`) names a setpoint, mode (0 manual, 1 auto) or output tag, inside the
  tag's range. It is refused when the pack marks the tag not settable, or when a setpoint is cascade-driven: one
  that moved more than `MAX_SETPOINT_MOVES_PER_DAY` times in the past day is written by a controller, not by
  operators (the same rule analytics uses to tell operator actions apart).
- An approved work order becomes a work order node, linked to the proposal, its case and its equipment.
- An approved setpoint change in a live database (a run of kind `live`) becomes a plant command (`plant_commands`),
  which the live simulator applies at its next scan or rejects with a reason. `sync_commands` copies the result
  onto the proposal: `applied` with `applied_at` (the plant time it was handled), or a plant rejection in its
  attributes. With batch data, approved setpoint and schedule changes are logged only.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import psycopg

from knowledge.graph import PostgresGraph
from shared.data import clock
from shared.data.timeseries import TimeSeriesReader
from shared.provenance import Provenance, from_human
from shared.schema import Edge, EdgeType, Node, NodeType
from shared.schema.ids import node_type_of
from shared.schema.nodes import ProposalKind, ProposalStatus, TagRole

EXPIRY = timedelta(hours=24)
MAX_SETPOINT_MOVES_PER_DAY = 6
APPROVER_ROLE = "approver"
EXPIRY_ACTOR = "system:expiry"
_END_OF_TIME = datetime(9999, 1, 1, tzinfo=timezone.utc)


class ApprovalError(ValueError):
    """A proposal or decision that the rules refuse. The message is safe to show to the user or the agent."""


class ProposalNotFound(LookupError):
    pass


class NotAllowed(PermissionError):
    pass


def _time(v: Any) -> datetime | None:
    return datetime.fromisoformat(v) if isinstance(v, str) else v


def _is(node_id: str, *types: NodeType) -> bool:
    try:
        return node_type_of(node_id) in types
    except ValueError:
        return False


def _asset_check(g: PostgresGraph, view, node_id: str, types: set[NodeType], what: str) -> Node:
    n = view.get_node(node_id) if _is(node_id, *types) else None
    if n is None:
        raise ApprovalError(f"no {what} {node_id!r}")
    return n


SETTABLE_ROLES = (TagRole.SP.value, TagRole.MODE.value, TagRole.OP.value)


def is_live(conn: psycopg.Connection) -> bool:
    """True in a live database: approved changes go to the plant."""
    return conn.execute("SELECT EXISTS (SELECT 1 FROM runs WHERE kind = 'live') AS live").fetchone()["live"]


def check_setpoint(conn: psycopg.Connection, view, reader: TimeSeriesReader, tag_id: str, value: float) -> Node:
    """Refuse changes that name no setpoint, mode or output tag, leave the range, target a tag the pack marks not
    settable, or target a cascade-driven setpoint."""
    tag = view.get_node(tag_id) if _is(tag_id, NodeType.TAG) else None
    if tag is None:
        raise ApprovalError(f"no tag {tag_id!r}")
    p = tag.props
    if p.get("role") not in SETTABLE_ROLES:
        raise ApprovalError(f"{tag_id} is not a setpoint, mode or output (role {p.get('role')}); "
                            "propose changes to SP, MODE or OP tags only")
    if p.get("attributes", {}).get("settable") is False:
        raise ApprovalError(f"{tag_id} is written by a controller every scan, so a change would be undone: "
                            "change the master loop's setpoint instead")
    if p.get("role") == TagRole.MODE.value and value not in (0, 1):
        raise ApprovalError(f"a mode is 0 (manual) or 1 (auto), not {value:g}")
    lo, hi = p.get("range_lo"), p.get("range_hi")
    if (lo is not None and value < lo) or (hi is not None and value > hi):
        raise ApprovalError(f"{value} {p.get('units', '')} is outside the range of {tag_id} ({lo} to {hi})")
    if p.get("role") != TagRole.SP.value:
        return tag
    now = reader.now()
    moves = [e for e in reader.events(start=now - timedelta(days=1)) if e.series_key == p["series_key"]]
    if len(moves) > MAX_SETPOINT_MOVES_PER_DAY:
        raise ApprovalError(f"{tag_id} is cascade-driven (moved {len(moves)} times in the past day, written by a "
                            "controller): change the master loop's setpoint instead")
    return tag


def create(conn: psycopg.Connection, session_id: str, *, kind: ProposalKind, title: str, reason: str,
           payload: dict[str, Any], provenance: Provenance, requested_by: str,
           estimated_cost: float | None = None, case_id: str | None = None) -> Node:
    """Write a pending proposal at the session's plant time. Validates its target first."""
    g = PostgresGraph(conn)
    view = g.view(session_id=session_id)
    reader = TimeSeriesReader(conn, session_id=session_id)
    now = reader.now()
    if case_id:
        _asset_check(g, view, case_id, {NodeType.CASE}, "case")
    payload = dict(payload)
    if kind is ProposalKind.SETPOINT_CHANGE:
        tag = check_setpoint(conn, view, reader, payload["tag_id"], float(payload["value"]))
        latest = reader.latest([tag.props["series_key"]])
        cur = latest.value.iloc[0] if len(latest) else None
        payload.update(units=tag.props.get("units"), current=None if cur is None else round(float(cur), 4))
    elif kind is ProposalKind.WORK_ORDER:
        _asset_check(g, view, payload["equipment_id"], {NodeType.EQUIPMENT, NodeType.COMPONENT}, "equipment")
    pid = g.next_record_id(NodeType.PROPOSAL)
    node = Node(id=pid, type=NodeType.PROPOSAL, event_time=now, provenance=provenance,
                props={"kind": kind.value, "title": title, "reason": reason, "payload": payload,
                       "estimated_cost": estimated_cost, "requested_by": requested_by,
                       "status": ProposalStatus.PENDING.value, "expires_at": (now + EXPIRY).isoformat()})
    with conn.transaction():
        g.upsert_node(node)
        if case_id:
            g.add_edge(Edge(src=pid, dst=case_id, type=EdgeType.PROPOSED_FOR, provenance=provenance))
    return node


def sync_commands(conn: psycopg.Connection) -> int:
    """Copy the plant's handling of approved changes onto their proposals. Returns how many were updated."""
    rows = conn.execute("SELECT * FROM plant_commands WHERE status <> 'pending' AND NOT synced ORDER BY id").fetchall()
    if not rows:
        return 0
    g = PostgresGraph(conn)
    raw = g.view(as_of=_END_OF_TIME)                  # the stored record, nothing masked
    for r in rows:
        with conn.transaction():
            p = raw.get_node(r["proposal_id"])
            if p is not None:
                at = r["handled_at"].isoformat()
                attrs = {**p.props.get("attributes", {}), "plant": r["status"], "handled_at": at}
                props = {**p.props}
                if r["status"] == "applied":
                    props.update(status=ProposalStatus.APPLIED.value, applied_at=at)
                    attrs.update(applied=True, log="applied by the plant")
                else:
                    attrs.update(applied=False, plant_reason=r["reason"], log=f"the plant refused it: {r['reason']}")
                g.upsert_node(p.model_copy(update={"props": {**props, "attributes": attrs}}))
            conn.execute("UPDATE plant_commands SET synced = true WHERE id = %s", (r["id"],))
    return len(rows)


def expire_due(conn: psycopg.Connection, until: datetime | None = None) -> int:
    """Mark pending proposals whose expiry is at or before `until` (default: the data's latest time) as expired.
    Also copies the plant's handling of approved changes onto their proposals (`sync_commands`)."""
    sync_commands(conn)
    until = until or clock.run_window(conn)[1]
    g = PostgresGraph(conn)
    n = 0
    for p in g.view(as_of=until).find_nodes(NodeType.PROPOSAL, props={"status": "pending"}, limit=100000):
        exp = _time(p.props.get("expires_at"))
        if exp is not None and exp <= until:
            props = {**p.props, "status": ProposalStatus.EXPIRED.value, "decided_by": EXPIRY_ACTOR,
                     "decided_at": exp.isoformat()}
            g.upsert_node(p.model_copy(update={"props": props}))
            n += 1
    return n


def decide(conn: psycopg.Connection, session_id: str, proposal_id: str, *, approve: bool, user_id: str,
           role: str = APPROVER_ROLE, note: str | None = None) -> dict[str, Any]:
    """Approve or reject a proposal at the session's plant time, as user `user_id`. Approvers only: the API verifies
    the role from the session token and passes it (default: already checked by the caller). Returns the proposal
    as `find_proposals` shows it. Raises ProposalNotFound, ApprovalError (a ValueError) or NotAllowed."""
    if role != APPROVER_ROLE:
        raise NotAllowed("only approvers can approve or reject proposals")
    expire_due(conn)
    g = PostgresGraph(conn)
    view = g.view(session_id=session_id)
    now = view.as_of()
    p = view.get_node(proposal_id) if _is(proposal_id, NodeType.PROPOSAL) else None
    if p is None:
        raise ProposalNotFound(f"no proposal {proposal_id!r} at this plant time")
    exp = _time(p.props.get("expires_at"))
    status = p.props["status"]          # as of this session's clock (later decisions are masked as pending)
    if status != ProposalStatus.PENDING.value:
        raise ApprovalError(f"{proposal_id} is already {status}")
    if exp is not None and now >= exp:
        raise ApprovalError(f"{proposal_id} expired at {exp:%Y-%m-%d %H:%M}")
    raw = g.view(as_of=clock.run_window(conn)[1]).get_node(proposal_id)
    if raw.props["status"] not in (ProposalStatus.PENDING.value, ProposalStatus.EXPIRED.value):
        raise ApprovalError(f"{proposal_id} was already {raw.props['status']} by {raw.props.get('decided_by')}")
    user = f"user:{user_id}"
    props = {**raw.props, "status": (ProposalStatus.APPROVED if approve else ProposalStatus.REJECTED).value,
             "decided_by": user, "decided_at": now.isoformat()}
    if note:
        props["attributes"] = {**props.get("attributes", {}), "decision_note": note}
    with conn.transaction():
        if approve and raw.props["kind"] == ProposalKind.WORK_ORDER.value:
            _work_order_from(g, view, raw, user_id, now)
        elif approve and raw.props["kind"] == ProposalKind.SETPOINT_CHANGE.value and is_live(conn):
            tag = view.get_node(raw.props["payload"]["tag_id"])
            conn.execute("INSERT INTO plant_commands (proposal_id, series_key, value, user_name, note) "
                         "VALUES (%s, %s, %s, %s, %s)",
                         (proposal_id, tag.props["series_key"], float(raw.props["payload"]["value"]), user,
                          f"{proposal_id}: {raw.props['title']}"))
            props["attributes"] = {**props.get("attributes", {}),
                                   "applied": False, "log": "approved; sent to the plant (applied at its next scan)"}
        elif approve:
            props["attributes"] = {**props.get("attributes", {}),
                                   "applied": False, "log": "approved; logged only (batch data)"}
        g.upsert_node(raw.model_copy(update={"props": props}))
    from agents.tools.core import proposal_summary
    return proposal_summary(view, view.get_node(proposal_id)).model_dump(mode="json")


def _work_order_from(g: PostgresGraph, view, proposal: Node, user_id: str, now: datetime) -> str:
    prov = from_human(user_id, method=f"approved {proposal.id}")
    pl = proposal.props["payload"]
    wo = g.next_record_id(NodeType.WORK_ORDER)
    g.upsert_node(Node(id=wo, type=NodeType.WORK_ORDER, event_time=now, provenance=prov,
                       props={"title": proposal.props["title"], "status": "approved",
                              "priority": pl.get("priority", "medium"),
                              "description": pl.get("description") or proposal.props["reason"],
                              "cost": proposal.props.get("estimated_cost")}))
    g.add_edge(Edge(src=proposal.id, dst=wo, type=EdgeType.RESULTED_IN, provenance=prov))
    g.add_edge(Edge(src=wo, dst=pl["equipment_id"], type=EdgeType.TARGETS, provenance=prov))
    for e, case in view.neighbors(proposal.id, [EdgeType.PROPOSED_FOR], "out"):
        g.add_edge(Edge(src=case.id, dst=wo, type=EdgeType.SPAWNED, provenance=prov))
    return wo
