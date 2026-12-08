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
from datetime import datetime

import psycopg

from analytics import explain, rul
from analytics.config import AnalyticsConfig, for_pack
from analytics.data import PlantData, load_plant
from analytics.detectors import baseline, control_loop, data_quality
from analytics.detectors.baseline import TagEpisode
from analytics.matching import Signature, best_matches
from knowledge.graph import Graph, PostgresGraph
from shared.data.clock import run_window
from shared.data.timeseries import TimeSeriesReader
from shared.provenance import from_analytic
from shared.schema import Edge, EdgeType, Node, NodeType, parse_id
from shared.schema.nodes import CaseStatus, Severity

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


def run_site(conn: psycopg.Connection, graph: Graph, plants: list[str] | None = None,
             cfg: AnalyticsConfig | dict[str, AnalyticsConfig] | None = None, pack=None) -> dict[str, dict]:
    """Detect and write alerts and cases for every loaded plant (or `plants`). Call clear() first when
    re-running. Settings: `cfg` (one for all plants, or per plant code), else the `pack`'s analytics section, else
    the core defaults. Returns counts per plant."""
    _, end = run_window(conn)
    view = graph.view(as_of=end)
    reader = TimeSeriesReader(conn, as_of=end)
    loaded = [r["plant"] for r in conn.execute("SELECT plant FROM runs ORDER BY plant").fetchall()]
    if isinstance(cfg, dict):
        cfgs = {p: cfg.get(p, AnalyticsConfig()) for p in loaded}
    elif cfg is not None:
        cfgs = {p: cfg for p in loaded}
    elif pack is not None:
        cfgs = for_pack(pack, loaded)
    else:
        cfgs = {p: AnalyticsConfig() for p in loaded}
    topo = topology(view)
    sigs = signatures(view)
    actions = {p: explain.operator_actions(reader.events(plant=p), cfgs[p].explain) for p in loaded}
    alerts_by_plant: dict[str, list[tuple[str, datetime, str]]] = {}
    counts = {}
    for plant in plant_order(plants or loaded, topo.feeders):
        data = load_plant(reader, plant)
        eps = detect_plant(data, topo.owner, cfgs[plant])
        alerts_by_plant[plant], counts[plant] = _write_plant(graph, view, data, eps, topo, sigs, actions,
                                                             alerts_by_plant, cfgs[plant])
    return counts


def _write_plant(graph, view, data, eps, topo, sigs, actions, alerts_by_plant, cfg):
    plant = data.plant
    drafts = group_alerts(eps, topo.owner, cfg.alerts.merge_gap)
    periods = explain.state_periods(data, cfg.operating_states, cfg.baseline.step)
    evidence = [e for e in eps if e.category != "data_quality"]
    counts = defaultdict(int)
    counts["tag_episodes"] = len(eps)
    written: list[tuple[str, datetime, str]] = []
    open_cases: list[dict] = []

    for a in drafts:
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
        aid = graph.next_record_id(NodeType.ALERT)
        graph.upsert_node(Node(id=aid, type=NodeType.ALERT, event_time=a.start, provenance=prov,
                               props={"severity": Severity.LOW if why else severity(a, cfg.alerts.high_severity_z), "detector": job,
                                      "message": message(a, view), "cleared_at": a.end, "category": a.category,
                                      "explanation": why.kind if why else None,
                                      "attributes": {"kinds": sorted(a.kinds)}}))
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
                case = {"id": graph.next_record_id(NodeType.CASE), "fm": top.failure_mode_id, "opened": a.start,
                        "ends": [], "conf": top.score, "alerts": [],
                        "title": f"Suspected {fm.props['name'].lower()}",
                        "affects": [eq.id for _, eq in view.neighbors(fm.id, [EdgeType.AFFECTS], "out")],
                        "rul": _remaining_life(data, top, sigs, abnormal, a.start, cfg)}
                open_cases.append(case)
                counts["cases"] += 1
            case["ends"].append(a.end)
            case["conf"] = max(case["conf"], top.score)
            case["alerts"].append(aid)

    for c in open_cases:
        closed = None if any(e is None for e in c["ends"]) else max(c["ends"])
        prov = from_analytic("matching", c["conf"], METHODS["matching"])
        graph.upsert_node(Node(id=c["id"], type=NodeType.CASE, event_time=c["opened"], provenance=prov,
                               props={"title": c["title"],
                                      "status": CaseStatus.CLOSED if closed else CaseStatus.OPEN,
                                      "closed_at": closed, "remaining_life": c["rul"],
                                      "summary": "Opened automatically: alerts match this failure mode's signature"}))
        graph.add_edge(Edge(src=c["id"], dst=c["fm"], type=EdgeType.SUSPECTS, provenance=prov,
                            props={"confidence": round(c["conf"], 2)}))
        for eq in c["affects"]:
            graph.add_edge(Edge(src=c["id"], dst=eq, type=EdgeType.CONCERNS, provenance=prov))
        for aid in c["alerts"]:
            graph.add_edge(Edge(src=aid, dst=c["id"], type=EdgeType.OPENED, provenance=prov))
    return written, dict(counts)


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
