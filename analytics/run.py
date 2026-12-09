"""Run analytics once over the loaded site and write alerts and cases to the graph (shared records).

Per plant (feeding plants first): data-quality checks, baseline deviation and control-loop checks find tag
episodes; episodes on the same equipment (or the same outage) become one alert. Each alert carries suggested
failure modes (signature matching). Alerts that follow an operator action, or an event or alert in a feeding plant,
are labelled with an explanation and an `explained_by` edge and open no case. Unexplained alerts whose best
suggestion is confident enough open or join a case; a case gets a remaining-life estimate made when it opens.

Each session's clock then reveals the records: an alert is visible from its event_time, its `cleared_at` only once
the clock passes it. Detection is causal, so the result equals running live.

Settings (detector tuning, alert and case rules, known operating states) come from the pack's `analytics:` section
over the core defaults (`analytics.config`).

    python -m analytics.run packs/<pack>
"""
from __future__ import annotations

import sys
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta

import psycopg

from analytics import explain, rul
from analytics.config import AnalyticsConfig, for_pack
from analytics.data import BaseWindow, PlantData, load_plant
from analytics.detectors import baseline, control_loop, data_quality
from analytics.detectors.baseline import TagEpisode
from analytics.matching import Signature, best_matches
from knowledge.graph import Graph, PostgresGraph
from shared.data.clock import run_window
from shared.data.timeseries import TimeSeriesReader
from shared.provenance import from_analytic
from shared.schema import Edge, EdgeType, Node, NodeType, parse_id
from shared.schema.nodes import CaseStatus, Severity
from shared.schema.timeseries import OperatorEvent

METHODS = {
    "baseline": "baseline-deviation v2",
    "data_quality": "outage, stuck and spike checks v1",
    "control_loop": "saturation, oscillation and valve-tracking checks v1",
    "matching": "signature matching v1",
    "explain": "operator-action and feeding-plant attribution v1",
}
ACTORS = [f"analytic:{j}" for j in METHODS]
DETECTOR_OF = {"process": "baseline", "data_quality": "data_quality", "control_loop": "control_loop"}
NOT_EXPLAINABLE = {"oscillation"}
NO_RULE_A = {"valve_tracking"}


@dataclass
class AlertDraft:
    category: str
    equipment_ids: list[str]
    start: datetime
    end: datetime | None
    tags: dict[str, TagEpisode] = field(default_factory=dict)   # series_key -> first episode

    @property
    def kinds(self) -> set[str]:
        return {e.kind for e in self.tags.values()}


# ---------------------------------------------------------------- topology from the graph

def topology(view) -> explain.Topology:
    owner, unit_of, feeds, tag_ids = {}, {}, defaultdict(set), {}
    for tag in view.find_nodes(NodeType.TAG, limit=100000):
        tag_ids[tag.props["series_key"]] = tag.id
        for _, n in view.neighbors(tag.id, [EdgeType.HAS_TAG], "in"):
            eq = n.id
            if n.type is NodeType.COMPONENT:
                eq = next(m.id for _, m in view.neighbors(n.id, [EdgeType.CONTAINS], "in"))
            owner[tag.props["series_key"]] = eq
    for eq in view.find_nodes(NodeType.EQUIPMENT, limit=100000):
        for _, u in view.neighbors(eq.id, [EdgeType.CONTAINS], "in"):
            unit_of[eq.id] = u.id
        for _, n in view.neighbors(eq.id, [EdgeType.FEEDS], "out"):
            feeds[eq.id].add(n.id)
    downstream = {}
    for eq in unit_of:
        seen, todo = {eq}, deque([eq])
        while todo:
            for n in feeds.get(todo.popleft(), ()):
                if n not in seen:
                    seen.add(n)
                    todo.append(n)
        downstream[eq] = seen
    feeders = defaultdict(list)
    for p in view.find_nodes(NodeType.PLANT, limit=1000):
        for _, n in view.neighbors(p.id, [EdgeType.FEEDS], "out"):
            feeders[n.props["code"]].append(p.props["code"])
    return explain.Topology(owner, unit_of, downstream, dict(feeders), tag_ids)


def signatures(view) -> list[Signature]:
    sigs = []
    for fm in view.find_nodes(NodeType.FAILURE_MODE, limit=10000):
        terms = tuple((n.id, e.props["direction"], float(e.props.get("weight", 1.0)))
                      for e, n in view.neighbors(fm.id, [EdgeType.INDICATED_BY], "out"))
        if terms:
            sigs.append(Signature(fm.id, terms))
    return sigs


def plant_order(plants: list[str], feeders: dict[str, list[str]]) -> list[str]:
    """Feeding plants first."""
    out, seen = [], set()

    def visit(p):
        if p in seen:
            return
        seen.add(p)
        for f in feeders.get(p, []):
            if f in plants:
                visit(f)
        out.append(p)
    for p in plants:
        visit(p)
    return out


# ---------------------------------------------------------------- grouping and messages

def group_alerts(eps: list[TagEpisode], owner: dict[str, str], merge_gap) -> list[AlertDraft]:
    """One alert per (equipment, category) per period of overlapping or close episodes; one per outage group."""
    buckets: dict[tuple, list[TagEpisode]] = defaultdict(list)
    for ep in eps:
        if ep.series_key not in owner:
            continue
        buckets[("group", ep.group) if ep.group else (owner[ep.series_key], ep.category)].append(ep)
    out = []
    for items in buckets.values():
        items.sort(key=lambda e: e.start)
        cur: AlertDraft | None = None
        for ep in items:
            eq = owner[ep.series_key]
            if cur is not None and (cur.end is None or ep.start <= cur.end + merge_gap):
                cur.tags.setdefault(ep.series_key, ep)
                cur.end = None if (cur.end is None or ep.end is None) else max(cur.end, ep.end)
                if eq not in cur.equipment_ids:
                    cur.equipment_ids.append(eq)
            else:
                cur = AlertDraft(ep.category, [eq], ep.start, ep.end, {ep.series_key: ep})
                out.append(cur)
    return sorted(out, key=lambda a: (a.start, a.equipment_ids[0]))


def message(a: AlertDraft, view) -> str:
    if "outage" in a.kinds:
        return f"Data outage: {len(a.tags)} tags {next(iter(a.tags.values())).detail}"
    eq_name = view.get_node(a.equipment_ids[0]).props["name"]
    parts = sorted(k.split(":", 1)[1] + (f" {e.detail}" if e.detail else "") for k, e in a.tags.items())
    head = {"process": "Abnormal readings on", "data_quality": "Data quality problem on",
            "control_loop": "Control loop problem on"}[a.category]
    return f"{head} {eq_name}: " + ", ".join(parts)


def severity(a: AlertDraft, high_z: float) -> Severity:
    if a.category == "data_quality":
        return Severity.LOW
    if a.category == "control_loop":
        return Severity.MEDIUM
    first = min(a.tags.values(), key=lambda e: e.start)
    return Severity.HIGH if first.z_at_start >= high_z else Severity.MEDIUM


# ---------------------------------------------------------------- the run

def detect_plant(data: PlantData, owner: dict[str, str], cfg: AnalyticsConfig) -> list[TagEpisode]:
    eps = data_quality.detect(data, cfg.data_quality)            # first: marks spikes for the others
    eps += baseline.detect(data, cfg.baseline)
    eps += control_loop.detect(data, owner, cfg.control_loop)
    return eps


def configs(conn, cfg=None, pack=None) -> dict[str, AnalyticsConfig]:
    loaded = [r["plant"] for r in conn.execute("SELECT plant FROM runs ORDER BY plant").fetchall()]
    if isinstance(cfg, dict):
        cfgs = {p: cfg.get(p, AnalyticsConfig()) for p in loaded}
    elif cfg is not None:
        cfgs = {p: cfg for p in loaded}
    elif pack is not None:
        cfgs = for_pack(pack, loaded)
    else:
        cfgs = {p: AnalyticsConfig() for p in loaded}
    return cfgs


def run_site(conn: psycopg.Connection, graph: Graph, plants: list[str] | None = None,
             cfg: AnalyticsConfig | dict[str, AnalyticsConfig] | None = None, pack=None) -> dict[str, dict]:
    """Detect and write alerts and cases for every loaded plant (or `plants`), over all the data. Call clear()
    first when re-running. Settings: `cfg` (one for all plants, or per plant code), else the `pack`'s analytics
    section, else the core defaults. Returns counts per plant."""
    return analyse(conn, graph, configs(conn, cfg, pack), plants, as_of=run_window(conn)[1])


@dataclass
class Segment:
    """A live analytics segment: detection with one baseline version, from `start` (its verdicts) on."""
    start: datetime
    load_from: datetime
    windows: dict[str, BaseWindow]
    carry_window: timedelta = timedelta(hours=6)


def operator_events(reader: TimeSeriesReader, plant: str) -> list[OperatorEvent]:
    """Operator entries from the plant's journal (live data, with who made them); else setpoint and mode changes
    derived from the data (batch runs)."""
    j = reader.journal()
    if not j.empty:
        j = j[j.series_key.str.startswith(f"{plant}:") & j.previous.notna() & j.value.notna()]
        return [OperatorEvent(series_key=r.series_key, timestamp=r.timestamp.to_pydatetime(),
                              previous=float(r.previous), value=float(r.value)) for r in j.itertuples()]
    return reader.events(plant=plant)


def seams(reader: TimeSeriesReader) -> list[datetime]:
    """Site-wide journal entries (e.g. a simulator upgrade): controlled values may step and settle after them."""
    j = reader.journal()
    return [] if j.empty else [t.to_pydatetime() for t in j[j.series_key == "SITE"].timestamp]


def analyse(conn: psycopg.Connection, graph: Graph, cfgs: dict[str, AnalyticsConfig], plants: list[str] | None,
            as_of: datetime, segment: Segment | None = None) -> dict[str, dict]:
    """Detect over data up to `as_of` and write alerts and cases. With a `segment` (live analytics), only data
    from `segment.load_from` is read, baselines come from its windows, alerts before `segment.start` are left alone,
    and records already written are updated in place (same ids) rather than duplicated."""
    view = graph.view(as_of=as_of)
    reader = TimeSeriesReader(conn, as_of=as_of)
    loaded = list(cfgs)
    topo = topology(view)
    sigs = signatures(view)
    actions = {p: explain.operator_actions(operator_events(reader, p), cfgs[p].explain) for p in loaded}
    seam_times = seams(reader)
    alerts_by_plant: dict[str, list[tuple[str, datetime, str]]] = {}
    counts = {}
    for plant in plant_order(plants or loaded, topo.feeders):
        if segment is None:
            data = load_plant(reader, plant)
        else:
            data = load_plant(reader, plant, start=segment.load_from, window=segment.windows.get(plant))
        if not data.raw:
            continue
        eps = detect_plant(data, topo.owner, cfgs[plant])
        alerts_by_plant[plant], counts[plant] = _write_plant(graph, view, data, eps, topo, sigs, actions,
                                                             alerts_by_plant, cfgs[plant], seam_times, segment)
    return counts


def alert_key(category: str, start: datetime, equipment_id: str) -> str:
    return f"{category}|{start.isoformat()}|{equipment_id}"


def plant_of(view, node: Node) -> str | None:
    """The plant of an alert or case (record ids carry no plant): from the equipment it is raised for or concerns."""
    edge = EdgeType.RAISED_FOR if node.type is NodeType.ALERT else EdgeType.CONCERNS
    for _, n in view.neighbors(node.id, [edge], "out"):
        return parse_id(n.id)[1]
    return None


def _existing(view, plant: str, segment: Segment | None):
    """Analytics records already written for the plant (live re-runs): alerts by key; open alerts from earlier
    segments by (category, first equipment); cases by key, and the open ones from earlier segments."""
    alerts, carry, cases, old_cases = {}, {}, {}, []
    if segment is None:
        return alerts, carry, cases, old_cases
    for n in view.find_nodes(NodeType.ALERT, limit=100000):
        key = n.props.get("attributes", {}).get("key")
        if key is None or not n.provenance.actor.startswith("analytic:") or parse_id(key.split("|", 2)[2])[1] != plant:
            continue
        alerts[key] = n
        if n.event_time < segment.start and n.props.get("cleared_at") is None:
            cat, _, eq = key.split("|", 2)
            carry[(cat, eq)] = n
    for n in view.find_nodes(NodeType.CASE, limit=100000):
        key = n.props.get("attributes", {}).get("key")
        if key is None or not n.provenance.actor.startswith("analytic:") or plant_of(view, n) != plant:
            continue
        cases[key] = n
        if n.event_time < segment.start and n.props.get("status") == CaseStatus.OPEN.value:
            old_cases.append(n)
    return alerts, carry, cases, old_cases


def _write_plant(graph, view, data, eps, topo, sigs, actions, alerts_by_plant, cfg, seam_times=(), segment=None):
    plant = data.plant
    drafts = group_alerts(eps, topo.owner, cfg.alerts.merge_gap)
    drafts = [a for a in drafts if not any(s <= a.start < s + cfg.alerts.seam_quiet for s in seam_times)]
    if segment is not None:
        drafts = [a for a in drafts if a.start >= segment.start]
    old_alerts, carry, old_case_by_key, old_open_cases = _existing(view, plant, segment)
    periods = explain.state_periods(data, cfg.operating_states, cfg.baseline.step)
    evidence = [e for e in eps if e.category != "data_quality"]
    counts = defaultdict(int)
    counts["tag_episodes"] = len(eps)
    written: list[tuple[str, datetime, str]] = []
    open_cases: list[dict] = []
    for c in old_open_cases:                         # open cases from earlier segments can still take alerts
        fm = next((m.id for _, m in view.neighbors(c.id, [EdgeType.SUSPECTS], "out")), None)
        ends = [m.props.get("cleared_at") for e, m in view.neighbors(c.id, [EdgeType.OPENED], "in")]
        open_cases.append({"id": c.id, "fm": fm, "opened": c.event_time, "ends": ends, "alerts": [],
                           "conf": c.provenance.confidence, "title": c.props["title"],
                           "affects": [m.id for _, m in view.neighbors(c.id, [EdgeType.CONCERNS], "out")],
                           "rul": c.props.get("remaining_life"), "old": c})

    for a in drafts:
        cont = carry.get((a.category, a.equipment_ids[0])) if segment else None
        if cont is not None and a.start <= segment.start + segment.carry_window:
            # the same alert, still active when the baseline was refreshed: extend it instead of a new one
            del carry[(a.category, a.equipment_ids[0])]
            graph.upsert_node(cont.model_copy(update={"props": {**cont.props, "cleared_at": _iso(a.end)}}))
            _extend_old_cases(open_cases, view, cont.id, a.end)
            written.append((cont.id, cont.event_time, a.category))
            counts["alerts_extended"] += 1
            continue
        # Evidence available at alert time only: episodes confirmed by then and active, or cleared recently.
        abnormal = {topo.tag_ids[e.series_key]: e.direction for e in evidence
                    if e.start <= a.start and (e.end is None or e.end > a.start - cfg.alerts.evidence_memory)
                    and e.series_key in topo.tag_ids}
        matches = best_matches(sigs, abnormal) if a.category != "data_quality" else []
        top = matches[0] if matches else None
        why = None
        if a.category != "data_quality" and not a.kinds <= NOT_EXPLAINABLE:
            why = explain.explain_state(set(a.tags), a.start, periods, topo)
            if why is None:
                why = explain.explain_local(a.equipment_ids, a.start, actions.get(plant, []), topo, cfg.explain,
                                            allow_in_force=not (a.kinds & NO_RULE_A))
            if why is None:
                why = explain.explain_cross_plant(plant, a.start, actions, alerts_by_plant, topo, cfg.explain)
        job = DETECTOR_OF[a.category]
        conf = top.score if top else (0.9 if a.category == "data_quality" else 0.3)
        prov = from_analytic(job, conf, METHODS[job])
        akey = alert_key(a.category, a.start, a.equipment_ids[0])
        aid = old_alerts[akey].id if akey in old_alerts else graph.next_record_id(NodeType.ALERT)
        graph.upsert_node(Node(id=aid, type=NodeType.ALERT, event_time=a.start, provenance=prov,
                               props={"severity": Severity.LOW if why else severity(a, cfg.alerts.high_severity_z), "detector": job,
                                      "message": message(a, view), "cleared_at": a.end, "category": a.category,
                                      "explanation": why.kind if why else None,
                                      "attributes": {"kinds": sorted(a.kinds), "key": akey}}))
        for eq in a.equipment_ids:
            graph.add_edge(Edge(src=aid, dst=eq, type=EdgeType.RAISED_FOR, provenance=prov))
        for key, ep in a.tags.items():
            if key in topo.tag_ids:
                graph.add_edge(Edge(src=aid, dst=topo.tag_ids[key], type=EdgeType.FIRED_ON, provenance=prov,
                                    props={"direction": ep.direction, "kind": ep.kind,
                                           "peak_z": round(ep.peak_z, 1), "confirmed_at": ep.start.isoformat()}))
        for m in matches:
            graph.add_edge(Edge(src=aid, dst=m.failure_mode_id, type=EdgeType.SUGGESTS,
                                props={"confidence": round(m.score, 2), "matched_tags": list(m.matched)},
                                provenance=from_analytic("matching", m.score, METHODS["matching"])))
        if why:
            for dst, props in why.targets:
                graph.add_edge(Edge(src=aid, dst=dst, type=EdgeType.EXPLAINED_BY, props=props,
                                    provenance=from_analytic("explain", 0.8, METHODS["explain"])))
        written.append((aid, a.start, a.category))
        counts["alerts"] += 1
        counts[f"alerts_{a.category}"] += 1
        if why:
            counts[f"explained_{why.kind}"] += 1
        elif a.category != "data_quality":
            counts["unexplained"] += 1

        if why is None and a.category != "data_quality" and top and top.score >= cfg.cases.threshold:
            case = next((c for c in open_cases if c["fm"] == top.failure_mode_id
                         and a.start - c["opened"] <= cfg.cases.window), None)
            if case is None:
                fm = view.get_node(top.failure_mode_id)
                ckey = f"{top.failure_mode_id}|{a.start.isoformat()}"
                old = old_case_by_key.get(ckey)
                case = {"id": old.id if old else graph.next_record_id(NodeType.CASE), "fm": top.failure_mode_id,
                        "opened": a.start, "key": ckey,
                        "ends": [], "conf": top.score, "alerts": [],
                        "title": f"Suspected {fm.props['name'].lower()}",
                        "affects": [eq.id for _, eq in view.neighbors(fm.id, [EdgeType.AFFECTS], "out")],
                        "rul": _remaining_life(data, top, sigs, abnormal, a.start, cfg)}
                open_cases.append(case)
                counts["cases"] += 1
            case["ends"].append(a.end)
            case["conf"] = max(case["conf"], top.score)
            case["alerts"].append(aid)

    if segment is not None and data.end > segment.start + segment.carry_window:
        for cont in carry.values():          # not seen again after the refresh: it cleared at the refresh
            graph.upsert_node(cont.model_copy(update={"props": {**cont.props, "cleared_at": _iso(segment.start)}}))
            _extend_old_cases(open_cases, view, cont.id, segment.start)
            counts["alerts_closed_at_refresh"] += 1

    for c in open_cases:
        ends = [_dt(e) for e in c["ends"]]
        closed = None if any(e is None for e in ends) else max(ends)
        if "old" in c and not c["alerts"] and not c.get("touched"):
            continue                                      # an earlier segment's case, unchanged
        prov = from_analytic("matching", c["conf"], METHODS["matching"])
        props = {"title": c["title"], "status": CaseStatus.CLOSED if closed else CaseStatus.OPEN,
                 "closed_at": closed, "remaining_life": c["rul"],
                 "summary": "Opened automatically: alerts match this failure mode's signature",
                 "attributes": {"key": c.get("key") or c["old"].props.get("attributes", {}).get("key")}}
        if "old" in c:
            props = {**c["old"].props, "status": props["status"].value, "closed_at": _iso(closed)}
        graph.upsert_node(Node(id=c["id"], type=NodeType.CASE, event_time=c["opened"], provenance=prov,
                               props=props))
        graph.add_edge(Edge(src=c["id"], dst=c["fm"], type=EdgeType.SUSPECTS, provenance=prov,
                            props={"confidence": round(c["conf"], 2)}))
        for eq in c["affects"]:
            graph.add_edge(Edge(src=c["id"], dst=eq, type=EdgeType.CONCERNS, provenance=prov))
        for aid in c["alerts"]:
            graph.add_edge(Edge(src=aid, dst=c["id"], type=EdgeType.OPENED, provenance=prov))
    return written, dict(counts)


def _iso(v):
    return v.isoformat() if isinstance(v, datetime) else v


def _dt(v):
    return datetime.fromisoformat(v) if isinstance(v, str) else v


def _extend_old_cases(open_cases: list[dict], view, alert_id: str, end) -> None:
    """An alert from an earlier segment changed its end: update the ends of the earlier cases it opened."""
    for c in open_cases:
        if "old" in c and alert_id in [m.id for _, m in view.neighbors(c["id"], [EdgeType.OPENED], "in")]:
            ids = [m.id for _, m in view.neighbors(c["id"], [EdgeType.OPENED], "in")]
            c["ends"][ids.index(alert_id)] = end
            c["touched"] = True


def _remaining_life(data, match, sigs, abnormal, at, cfg):
    """Estimate on the matched signature tag with the largest weight that deviates in its expected direction."""
    sig = next(s for s in sigs if s.failure_mode_id == match.failure_mode_id)
    for tag, direction, _ in sorted(sig.terms, key=lambda t: -t[2]):
        if tag in match.matched and direction in ("up", "down") and abnormal.get(tag) == direction:
            _, plant, local = parse_id(tag)
            key = f"{plant}:{local}"
            if plant == data.plant and key in data.raw:
                est = rul.estimate(data, key, tag, direction, at, cfg.rul)
                if est is not None:
                    return est.model_dump(mode="json")
    return None


def run(conn: psycopg.Connection, graph: Graph, plant: str, cfg: AnalyticsConfig | None = None, pack=None) -> dict:
    """One plant only (alerts of plants feeding it are not written, so it can't attribute to them)."""
    return run_site(conn, graph, [plant], cfg, pack)[plant]


def clear(graph: Graph) -> int:
    return sum(graph.delete_by_actor(a) for a in ACTORS)


def main() -> None:
    from shared.db import connect
    from shared.packs import load_pack
    if len(sys.argv) != 2:
        sys.exit("usage: python -m analytics.run <pack folder>")
    pack = load_pack(sys.argv[1])
    with connect() as conn:
        g = PostgresGraph(conn)
        clear(g)
        for p, c in run_site(conn, g, pack=pack).items():
            print(p, c)


if __name__ == "__main__":
    main()
