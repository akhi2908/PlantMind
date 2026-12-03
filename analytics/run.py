"""Run analytics once over the loaded run and write alerts and cases to the graph (shared records).

Each session's clock then reveals them: an alert is visible from its event_time, its `cleared_at` only once
the clock passes it. Detection is causal, so the result equals running live.

    python -m analytics.run
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta

import pandas as pd
import psycopg

from analytics.detectors.baseline import BaselineConfig, TagEpisode, episodes, zscores
from analytics.matching import Signature, best_matches
from knowledge.graph import Graph, PostgresGraph
from shared.data.clock import run_window
from shared.data.timeseries import TimeSeriesReader
from shared.provenance import from_analytic
from shared.schema import Edge, EdgeType, Node, NodeType, parse_id
from shared.schema.nodes import CaseStatus, Severity

JOB = "baseline"
ACTOR = f"analytic:{JOB}"
METHOD = "baseline-deviation v1 + signature matching v1"
CASE_THRESHOLD = 0.5            # open or join a case when the best suggestion reaches this confidence
CASE_WINDOW = timedelta(days=2)


@dataclass
class AlertDraft:
    equipment_id: str
    start: datetime
    end: datetime | None
    tags: dict[str, TagEpisode] = field(default_factory=dict)   # tag node id -> episode

    @property
    def peak_z(self) -> float:
        return max(e.peak_z for e in self.tags.values())


def owner_equipment(view) -> dict[str, str]:
    """series_key -> equipment node id (tags on a component belong to its equipment)."""
    out = {}
    for tag in view.find_nodes(NodeType.TAG, limit=100000):
        for e, n in view.neighbors(tag.id, [EdgeType.HAS_TAG], "in"):
            eq = n.id
            if n.type is NodeType.COMPONENT:
                eq = next(m.id for _, m in view.neighbors(n.id, [EdgeType.CONTAINS], "in"))
            out[tag.props["series_key"]] = eq
    return out


def signatures(view) -> list[Signature]:
    sigs = []
    for fm in view.find_nodes(NodeType.FAILURE_MODE, limit=10000):
        terms = tuple((n.id, e.props["direction"], float(e.props.get("weight", 1.0)))
                      for e, n in view.neighbors(fm.id, [EdgeType.INDICATED_BY], "out"))
        if terms:
            sigs.append(Signature(fm.id, terms))
    return sigs


def group_alerts(eps: list[TagEpisode], owner: dict[str, str], tag_ids: dict[str, str],
                 cfg: BaselineConfig) -> list[AlertDraft]:
    """One alert per equipment per period of overlapping (or nearly overlapping) tag episodes."""
    by_eq: dict[str, list[TagEpisode]] = defaultdict(list)
    for ep in eps:
        if ep.series_key in owner:
            by_eq[owner[ep.series_key]].append(ep)
    out = []
    for eq, items in by_eq.items():
        items.sort(key=lambda e: e.start)
        cur: AlertDraft | None = None
        for ep in items:
            if cur is not None and (cur.end is None or ep.start <= cur.end + cfg.clear_after):
                cur.tags.setdefault(tag_ids[ep.series_key], ep)
                cur.end = None if (cur.end is None or ep.end is None) else max(cur.end, ep.end)
            else:
                cur = AlertDraft(eq, ep.start, ep.end, {tag_ids[ep.series_key]: ep})
                out.append(cur)
    return sorted(out, key=lambda a: a.start)


def run(conn: psycopg.Connection, graph: Graph, plant: str, cfg: BaselineConfig = BaselineConfig()) -> dict:
    """Detect and write alerts and cases for one plant. Call clear() first when re-running."""
    start, end = run_window(conn)
    view = graph.view(as_of=end)
    reader = TimeSeriesReader(conn, as_of=end)
    tags = reader.tags(plant)
    tags = tags[~tags.role.isin(["SP", "MODE"])]
    spans = dict(zip(tags.series_key, tags.range_hi - tags.range_lo))
    long = reader.query(list(tags.series_key), resample=cfg.step)
    wide = long.pivot(index="timestamp", columns="series_key", values="value").asfreq(cfg.step)
    eps = episodes(zscores(wide, spans, cfg), cfg)

    owner = owner_equipment(view)
    tag_ids = {t.props["series_key"]: t.id for t in view.find_nodes(NodeType.TAG, plant=plant, limit=100000)}
    sigs = signatures(view)
    alerts = group_alerts(eps, owner, tag_ids, cfg)
    open_cases: list[dict] = []
    counts = {"tag_episodes": len(eps), "alerts": 0, "cases": 0}

    for a in alerts:
        # Evidence available at alert time only: tag episodes confirmed by then and not yet cleared.
        abnormal = {tag_ids[e.series_key]: e.direction for e in eps
                    if e.start <= a.start and (e.end is None or e.end > a.start) and e.series_key in tag_ids}
        matches = best_matches(sigs, abnormal)
        top = matches[0] if matches else None
        sev = Severity.HIGH if a.peak_z >= 8 else Severity.MEDIUM
        eq_name = view.get_node(a.equipment_id).props["name"]
        names = ", ".join(sorted(parse_id(t)[2] for t in a.tags))
        msg = f"Abnormal readings on {eq_name}: {names}"
        conf = top.score if top else 0.3
        aid = graph.next_record_id(NodeType.ALERT)
        graph.upsert_node(Node(id=aid, type=NodeType.ALERT, event_time=a.start,
                               props={"severity": sev, "detector": JOB, "message": msg, "cleared_at": a.end},
                               provenance=from_analytic(JOB, conf, METHOD)))
        prov = from_analytic(JOB, conf, METHOD)
        graph.add_edge(Edge(src=aid, dst=a.equipment_id, type=EdgeType.RAISED_FOR, provenance=prov))
        for tid, ep in a.tags.items():
            graph.add_edge(Edge(src=aid, dst=tid, type=EdgeType.FIRED_ON, provenance=prov,
                                props={"direction": ep.direction, "peak_z": round(ep.peak_z, 1),
                                       "confirmed_at": ep.start.isoformat()}))
        for m in matches:
            graph.add_edge(Edge(src=aid, dst=m.failure_mode_id, type=EdgeType.SUGGESTS,
                                props={"confidence": round(m.score, 2), "matched_tags": list(m.matched)},
                                provenance=from_analytic(JOB, m.score, METHOD)))
        counts["alerts"] += 1

        if top and top.score >= CASE_THRESHOLD:
            case = next((c for c in open_cases if c["fm"] == top.failure_mode_id
                         and a.start - c["opened"] <= CASE_WINDOW), None)
            if case is None:
                cid = graph.next_record_id(NodeType.CASE)
                fm = view.get_node(top.failure_mode_id)
                case = {"id": cid, "fm": top.failure_mode_id, "opened": a.start, "ends": [a.end], "conf": top.score}
                open_cases.append(case)
                counts["cases"] += 1
                case["title"] = f"Suspected {fm.props['name'].lower()}"
                case["affects"] = [eq.id for _, eq in view.neighbors(fm.id, [EdgeType.AFFECTS], "out")]
            else:
                case["ends"].append(a.end)
                case["conf"] = max(case["conf"], top.score)
            case.setdefault("alerts", []).append(aid)

    for c in open_cases:
        closed = None if any(e is None for e in c["ends"]) else max(c["ends"])
        prov = from_analytic(JOB, c["conf"], METHOD)
        graph.upsert_node(Node(id=c["id"], type=NodeType.CASE, event_time=c["opened"], provenance=prov,
                               props={"title": c["title"],
                                      "status": CaseStatus.CLOSED if closed else CaseStatus.OPEN,
                                      "closed_at": closed,
                                      "summary": "Opened automatically: alerts match this failure mode's signature"}))
        graph.add_edge(Edge(src=c["id"], dst=c["fm"], type=EdgeType.SUSPECTS, provenance=prov,
                            props={"confidence": round(c["conf"], 2)}))
        for eq in c["affects"]:
            graph.add_edge(Edge(src=c["id"], dst=eq, type=EdgeType.CONCERNS, provenance=prov))
        for aid in c["alerts"]:
            graph.add_edge(Edge(src=aid, dst=c["id"], type=EdgeType.OPENED, provenance=prov))
    return counts


def clear(graph: Graph) -> int:
    return graph.delete_by_actor(ACTOR)


def main() -> None:
    from shared.db import connect
    with connect() as conn:
        plants = [r["plant"] for r in conn.execute("SELECT plant FROM runs ORDER BY plant").fetchall()]
        g = PostgresGraph(conn)
        clear(g)
        for p in plants:
            print(p, run(conn, g, p))


if __name__ == "__main__":
    main()
