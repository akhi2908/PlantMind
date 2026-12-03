"""Implementations of the agent tools. Pure functions of a `ToolContext`: they read only through the
clock-capped time-series reader and a session-bound graph view."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

import psycopg

from agents.tools.spec import (AlertSummary, FindAlertsInput, FindAlertsOutput, SubgraphInput, SubgraphOutput,
                               TagHistoryInput, TagHistoryOutput)
from knowledge.graph import PostgresGraph
from shared.data.timeseries import TimeSeriesReader
from shared.schema import EdgeType, NodeType, series_key_of_tag_id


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
    df = r.query(series_key_of_tag_id(inp.tag_id), start=now - timedelta(hours=inp.hours_back),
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
            confidence=a.provenance.confidence))
        if len(out) >= inp.limit:
            break
    return FindAlertsOutput(plant_time=now, alerts=out)
