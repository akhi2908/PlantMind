"""Explain alerts that are not faults: responses to operator actions, and effects of a feeding plant.

Operator events are setpoint and mode changes from the read API (`TimeSeriesReader.events`). A setpoint that moves
often (e.g. one written by a cascade master) is not an operator action: a series that changed more than
`max_changes_per_day` times a day in the first `learn` period is ignored throughout, and any change on a series
that changed that often in the 24 h before is skipped.

An alert is an **expected response** (rule A or B) when an operator event comes before it and:
  A. the event's tag is on the same equipment as the alert, and the change is still in force (no later event on
     the same tag before the alert); or
  B. the event's equipment, or equipment in its unit, is the alert's equipment (or equipment in the alert's unit)
     or upstream of it (`feeds` edges), and the alert starts within `response_window` of the event. Units widen
     both ends because control valves usually sit outside the `feeds` chain.
An alert in a plant fed by another plant (plant-level `feeds`) is **upstream_plant** (rule C) when an operator
event or an alert in the feeding plant comes before it within `cross_window`.

Only data before the alert is used. Data-quality and oscillation alerts are never explained: an operator action
doesn't make a transmitter freeze or a loop hunt. Valve-tracking alerts only by rules B and C (a large, fast move
makes a valve lag its output for a while; a change long in force does not).
"""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta

from shared.schema.timeseries import OperatorEvent


@dataclass(frozen=True)
class ExplainConfig:
    response_window: timedelta = timedelta(hours=12)
    cross_window: timedelta = timedelta(hours=6)
    max_changes_per_day: int = 6
    learn: timedelta = timedelta(days=1)


@dataclass
class Explanation:
    kind: str                     # AlertExplanation value
    targets: list[tuple[str, dict]]   # (node id to point at, edge props)


@dataclass
class Topology:
    """Asset structure needed to explain alerts (read from the graph)."""
    owner: dict[str, str]                      # series_key -> equipment id
    unit_of: dict[str, str]                    # equipment id -> unit id
    downstream: dict[str, set[str]]            # equipment id -> equipment reachable through feeds (incl. itself)
    feeders: dict[str, list[str]]              # plant code -> plant codes that feed it
    tag_ids: dict[str, str]                    # series_key -> tag node id


def operator_actions(events: list[OperatorEvent], cfg: ExplainConfig) -> list[OperatorEvent]:
    events = sorted(events, key=lambda x: x.timestamp)
    if not events:
        return []
    t0 = events[0].timestamp          # events start with the data (first change after the first point)
    early: dict[str, int] = defaultdict(int)
    for e in events:
        if e.timestamp - t0 <= cfg.learn:
            early[e.series_key] += 1
    per_day = cfg.max_changes_per_day * cfg.learn / timedelta(days=1)
    recent: dict[str, deque[datetime]] = defaultdict(deque)     # changes in the trailing 24 h, per series
    out = []
    for e in events:
        if early[e.series_key] > per_day:
            continue
        q = recent[e.series_key]
        while q and e.timestamp - q[0] > timedelta(days=1):
            q.popleft()
        if len(q) < cfg.max_changes_per_day:
            out.append(e)
        q.append(e.timestamp)
    return out


def _event_props(e: OperatorEvent, t: datetime, kind: str = "operator_action") -> dict:
    return {"kind": kind, "event_time": e.timestamp.isoformat(), "previous": e.previous, "value": e.value,
            "lag_minutes": round((t - e.timestamp).total_seconds() / 60)}


def _unit_mates(eqs, topo: Topology) -> set[str]:
    units = {topo.unit_of.get(e) for e in eqs} - {None}
    return set(eqs) | {q for q, u in topo.unit_of.items() if u in units}


def explain_local(alert_eqs: list[str], start: datetime, actions: list[OperatorEvent], topo: Topology,
                  cfg: ExplainConfig, allow_in_force: bool = True) -> Explanation | None:
    """Rules A and B for one alert. `actions` are the plant's operator actions (all of them; only earlier ones
    are used)."""
    before = [e for e in actions if e.timestamp <= start]
    hits: list[OperatorEvent] = []
    for e in before:
        eq = topo.owner.get(e.series_key)
        if eq is None:
            continue
        in_force = not any(x.series_key == e.series_key and e.timestamp < x.timestamp <= start for x in before)
        if allow_in_force and eq in alert_eqs and in_force:                         # rule A
            hits.append(e)
            continue
        if start - e.timestamp > cfg.response_window:
            continue
        targets = _unit_mates(alert_eqs, topo)
        if any(a in topo.downstream.get(s, {s}) for s in _unit_mates([eq], topo) for a in targets):  # rule B
            hits.append(e)
    if not hits:
        return None
    latest = max(hits, key=lambda e: e.timestamp)
    return Explanation("expected_response", [(topo.tag_ids[latest.series_key], _event_props(latest, start))])


def explain_cross_plant(plant: str, start: datetime, actions_by_plant: dict[str, list[OperatorEvent]],
                        alerts_by_plant: dict[str, list[tuple[str, datetime, str]]], topo: Topology,
                        cfg: ExplainConfig) -> Explanation | None:
    """Rule C. alerts_by_plant: {plant: [(alert id, start, category)]} for alerts already written in feeding plants.
    Points at the latest operator action in the window and at the earliest alert (process alerts first)."""
    targets: list[tuple[str, dict]] = []
    for up in topo.feeders.get(plant, []):
        evs = [e for e in actions_by_plant.get(up, []) if timedelta(0) <= start - e.timestamp <= cfg.cross_window]
        if evs:
            e = max(evs, key=lambda x: x.timestamp)
            targets.append((topo.tag_ids[e.series_key], _event_props(e, start)))
        als = [(a, t, c) for a, t, c in alerts_by_plant.get(up, [])
               if timedelta(0) <= start - t <= cfg.cross_window and c != "data_quality"]
        if als:
            a, t, _ = min(als, key=lambda x: (x[2] != "process", x[1]))
            targets.append((a, {"kind": "upstream_alert", "event_time": t.isoformat(),
                                "lag_minutes": round((start - t).total_seconds() / 60)}))
    return Explanation("upstream_plant", targets) if targets else None
