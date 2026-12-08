"""What happened in the plant up to `until`, read through the data layer only (graph view and time-series read API,
both capped at `until`). Future-dated props (a case's `closed_at`, an alert's `cleared_at`) come back masked by the
view, so a record never knows more than the plant did at `until`."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

import psycopg

from analytics.config import for_pack
from analytics.explain import operator_actions
from knowledge.graph import Graph
from shared.data.clock import run_window
from shared.data.timeseries import TimeSeriesReader
from shared.schema import EdgeType, NodeType, parse_id


@dataclass(frozen=True)
class Equipment:
    id: str
    plant: str
    local: str
    name: str
    equipment_class: str
    criticality: str


@dataclass
class AlertFact:
    id: str
    plant: str
    time: datetime
    cleared: datetime | None
    message: str
    category: str
    severity: str
    explanation: str | None
    equipment: list[Equipment]
    case_id: str | None = None


@dataclass
class CaseFact:
    id: str
    plant: str
    opened: datetime
    closed: datetime | None
    title: str
    failure_mode: str | None          # name
    failure_mode_id: str | None
    failure_mode_text: str
    confidence: float
    equipment: list[Equipment]
    alerts: list[AlertFact] = field(default_factory=list)
    remaining_life: dict | None = None


@dataclass
class ActionFact:
    plant: str
    time: datetime
    tag: str                          # historian name without the plant prefix
    description: str
    units: str
    role: str                         # SP or MODE
    previous: float
    value: float
    equipment: Equipment | None


@dataclass
class Timeline:
    start: datetime                   # start of the data (run-relative keys count from here)
    until: datetime
    plants: list[str]
    cases: list[CaseFact]
    alerts: list[AlertFact]
    actions: list[ActionFact]


def _equipment(node) -> Equipment:
    _, plant, local = parse_id(node.id)
    return Equipment(node.id, plant, local, node.props["name"], node.props["equipment_class"],
                     node.props.get("criticality", "medium"))


def collect(conn: psycopg.Connection, graph: Graph, pack, until: datetime | None = None) -> Timeline:
    start, end = run_window(conn)
    until = min(until or end, end)
    view = graph.view(as_of=until)
    reader = TimeSeriesReader(conn, as_of=until)
    plants = [r["plant"] for r in conn.execute("SELECT plant FROM runs ORDER BY plant").fetchall()]

    alerts: dict[str, AlertFact] = {}
    for a in view.find_nodes(NodeType.ALERT, limit=100000):
        eqs = [_equipment(n) for _, n in view.neighbors(a.id, [EdgeType.RAISED_FOR], "out")]
        if not eqs:
            continue
        p = a.props
        alerts[a.id] = AlertFact(a.id, eqs[0].plant, a.event_time, _dt(p.get("cleared_at")), p["message"],
                                 p.get("category", "process"), p["severity"], p.get("explanation"), eqs)

    cases = []
    for c in view.find_nodes(NodeType.CASE, limit=100000):
        if c.session_id is not None:
            continue
        fms = view.neighbors(c.id, [EdgeType.SUSPECTS], "out")
        fm_edge, fm = fms[0] if fms else (None, None)
        eqs = [_equipment(n) for _, n in view.neighbors(c.id, [EdgeType.CONCERNS], "out")
               if n.type is NodeType.EQUIPMENT]
        case_alerts = sorted((alerts[n.id] for _, n in view.neighbors(c.id, [EdgeType.OPENED], "in")
                              if n.id in alerts), key=lambda x: x.time)
        for a in case_alerts:
            a.case_id = c.id
        # Equipment the suspected failure mode affects first (where the work is), then where the alerts were raised.
        seen = []
        for e in eqs + [e for a in case_alerts for e in a.equipment]:
            if e not in seen:
                seen.append(e)
        plant = seen[0].plant if seen else (parse_id(fm.id)[1] if fm else None)
        if plant is None:
            continue
        fm_text = ""
        if fm is not None:
            fp = fm.props
            fm_text = fp["description"] + ("\nSymptoms: " + "; ".join(fp["symptoms"]) if fp.get("symptoms") else "")
        cases.append(CaseFact(c.id, plant, c.event_time, _dt(c.props.get("closed_at")), c.props["title"],
                              fm.props["name"] if fm else None, fm.id if fm else None, fm_text,
                              float((fm_edge.props if fm_edge else {}).get("confidence", c.provenance.confidence)),
                              seen, case_alerts, c.props.get("remaining_life")))

    cfgs = for_pack(pack, plants)
    owner = _tag_owner(view)
    actions = []
    for plant in plants:
        tags = reader.tags(plant).set_index("series_key")
        for e in operator_actions(reader.events(plant=plant), cfgs[plant].explain):
            r = tags.loc[e.series_key]
            actions.append(ActionFact(plant, e.timestamp, r.tag, r.description, r.units, r.role, e.previous, e.value,
                                      owner.get(e.series_key)))
    return Timeline(start, until, plants, sorted(cases, key=lambda c: c.opened),
                    sorted(alerts.values(), key=lambda a: a.time), sorted(actions, key=lambda a: a.time))


def _tag_owner(view) -> dict[str, Equipment]:
    out = {}
    for tag in view.find_nodes(NodeType.TAG, limit=100000):
        for _, n in view.neighbors(tag.id, [EdgeType.HAS_TAG], "in"):
            eq = n
            if n.type is NodeType.COMPONENT:
                eq = next(m for _, m in view.neighbors(n.id, [EdgeType.CONTAINS], "in"))
            out[tag.props["series_key"]] = _equipment(eq)
    return out


def _dt(v) -> datetime | None:
    if v is None or isinstance(v, datetime):
        return v
    return datetime.fromisoformat(v)
