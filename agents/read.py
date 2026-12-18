"""Read views for the web UI: the plant, alerts, cases, documents, KPIs, work orders, proposals and graph
neighbourhoods. Every function reads through a session's clock-capped time-series reader and graph view, so
nothing after the session's clock is returned. Generic: names and structure come from the graph and the pack.
"""
from __future__ import annotations

import json
import math
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd

from agents.tools.core import ToolContext
from knowledge.graph import PostgresGraph
from shared.data.clock import run_window
from shared.packs import analytics_settings, kpi_tags, evaluate_kpi, load_pack
from shared.schema import EdgeType, Node, NodeType, parse_id, series_key_of_tag_id
from shared.schema.pack import PlantAnalytics

ROOT = Path(__file__).resolve().parents[1]
E = EdgeType


def _ts(v: Any) -> str | None:
    """ISO time in one format (`+00:00`), whether given a datetime or a stored string."""
    if v is None:
        return None
    return (v if isinstance(v, datetime) else datetime.fromisoformat(str(v))).isoformat()


def label(n: Node) -> str:
    p = n.props
    return p.get("name") or p.get("title") or p.get("message") or p.get("description") or parse_id(n.id)[2]


def node_brief(n: Node) -> dict[str, Any]:
    return {"id": n.id, "type": n.type.value, "label": label(n), "plant": parse_id(n.id)[1],
            "time": _ts(n.event_time)}


# ---------------------------------------------------------------- plant hierarchy (static, cached briefly)

_HIER: dict[str, tuple[float, list[dict]]] = {}
_HIER_TTL_S = 60.0


def clear_cache() -> None:
    _HIER.clear()


def _hierarchy(ctx: ToolContext) -> list[dict]:
    """Plants > units > equipment (> components) with their tags. Assets carry no event_time, so this is the
    same for every session; it is cached for a minute per database."""
    key = ctx.conn.info.dbname
    hit = _HIER.get(key)
    if hit and time.monotonic() - hit[0] < _HIER_TTL_S:
        return hit[1]
    view = ctx.view

    def kids(nid: str, t: NodeType) -> list[Node]:
        return [n for e, n in view.neighbors(nid, [E.CONTAINS], "out") if n.type is t]

    def tags(nid: str) -> list[dict]:
        return [{"id": n.id, "tag": parse_id(n.id)[2], "description": n.props["description"],
                 "units": n.props["units"], "role": n.props["role"], "series_key": n.props["series_key"],
                 "range_lo": n.props.get("range_lo"), "range_hi": n.props.get("range_hi")}
                for e, n in view.neighbors(nid, [E.HAS_TAG], "out") if n.type is NodeType.TAG]

    plants = []
    for pl in view.find_nodes(NodeType.PLANT):
        units = []
        for u in kids(pl.id, NodeType.UNIT):
            eqs = []
            for eq in kids(u.id, NodeType.EQUIPMENT):
                comps = [{"id": c.id, "label": label(c), "tags": tags(c.id)}
                         for c in kids(eq.id, NodeType.COMPONENT)]
                own = tags(eq.id)
                eqs.append({"id": eq.id, "label": label(eq), "equipment_class": eq.props.get("equipment_class"),
                            "criticality": eq.props.get("criticality"), "components": comps,
                            "tags": own + [t for c in comps for t in c["tags"]]})
            units.append({"id": u.id, "label": label(u), "equipment": eqs})
        plants.append({"id": pl.id, "code": pl.props.get("code"), "label": label(pl), "units": units})
    _HIER[key] = (time.monotonic(), plants)
    return plants


def _sites(ctx: ToolContext) -> list[dict]:
    """Site elements and the plants they contain. There is no separate enterprise record; the site is the root."""
    view = ctx.view
    out = []
    for s in view.find_nodes(NodeType.SITE):
        plant_ids = [n.id for e, n in view.neighbors(s.id, [E.CONTAINS], "out") if n.type is NodeType.PLANT]
        out.append({"id": s.id, "label": label(s), "location": s.props.get("location"), "plant_ids": plant_ids})
    return out


# ---------------------------------------------------------------- alerts

def alert_kind(props: dict) -> str:
    """How the UI shows an alert: a fault (unexplained process), explained by an operator action or by an upstream
    plant, a data-quality problem, or a control-loop problem."""
    if props.get("explanation") == "expected_response":
        return "operator"
    if props.get("explanation") == "upstream_plant":
        return "upstream"
    if props.get("category") == "data_quality":
        return "data_quality"
    if props.get("category") == "control_loop":
        return "control_loop"
    return "fault"


def _alert_detail(view, a: Node) -> dict[str, Any]:
    nb = view.neighbors(a.id, direction="out")
    eq = next((n for e, n in nb if e.type is E.RAISED_FOR), None)
    explained = []
    for e, n in nb:
        if e.type is not E.EXPLAINED_BY:
            continue
        plant = parse_id(n.id)[1]
        if n.type is NodeType.ALERT:
            src_eq = next((m for f, m in view.neighbors(n.id, [E.RAISED_FOR], "out")), None)
            plant = parse_id(src_eq.id)[1] if src_eq else None
        explained.append({"id": n.id, "type": n.type.value, "label": label(n), "plant": plant,
                          "kind": e.props.get("kind"), "event_time": e.props.get("event_time"),
                          "lag_minutes": e.props.get("lag_minutes"), "previous": e.props.get("previous"),
                          "value": e.props.get("value")})
    p = a.props
    return {
        "id": a.id, "time": _ts(a.event_time), "severity": p["severity"], "message": p["message"],
        "detector": p.get("detector"), "category": p.get("category", "process"), "explanation": p.get("explanation"),
        "kind": alert_kind(p), "cleared_at": _ts(p.get("cleared_at")), "active": p.get("cleared_at") is None,
        "confidence": a.provenance.confidence,
        "source": a.provenance.source.value,
        "actor": a.provenance.actor,
        "method": a.provenance.method,
        "plant": parse_id(eq.id)[1] if eq else None,
        "equipment": {"id": eq.id, "label": label(eq)} if eq else None,
        "tags": [{"id": n.id, "direction": e.props.get("direction")} for e, n in nb if e.type is E.FIRED_ON],
        "suggested_failure_modes": [{"id": n.id, "label": label(n), "confidence": e.props.get("confidence")}
                                    for e, n in nb if e.type is E.SUGGESTS],
        "case_id": next((n.id for e, n in nb if e.type is E.OPENED), None),
        "explained_by": explained,
    }


def alerts(ctx: ToolContext, hours: float | None = None, plant: str | None = None,
           equipment_id: str | None = None, kinds: set[str] | None = None, limit: int = 200) -> dict[str, Any]:
    view = ctx.view
    now = view.as_of()
    since = now - timedelta(hours=hours) if hours else None
    nodes = [a for a in view.find_nodes(NodeType.ALERT, limit=100000) if since is None or a.event_time >= since]
    out = []
    for a in sorted(nodes, key=lambda n: n.event_time, reverse=True):
        if kinds and alert_kind(a.props) not in kinds:
            continue
        d = _alert_detail(view, a)
        if plant and d["plant"] != plant:
            continue
        if equipment_id and (d["equipment"] or {}).get("id") != equipment_id:
            continue
        out.append(d)
        if len(out) >= limit:
            break
    return {"plant_time": _ts(now), "alerts": out}


# ---------------------------------------------------------------- plant view

def _latest(ctx: ToolContext, now: datetime, keys: list[str], window_h: float = 6) -> dict[str, Any]:
    """Latest point per tag at the clock. Reads a recent window (fast on the time index) and asks the full
    `latest` only for tags silent in that window (historians compress, so a steady tag may store nothing)."""
    df = ctx.reader.query(keys, start=now - timedelta(hours=window_h)) if keys else pd.DataFrame()
    out = {r.series_key: r for r in df.groupby("series_key").tail(1).itertuples()} if len(df) else {}
    missing = [k for k in keys if k not in out]
    if missing:
        out.update({r.series_key: r for r in ctx.reader.latest(missing).itertuples()})
    return out

def plant(ctx: ToolContext) -> dict[str, Any]:
    """The plant as of the session clock: hierarchy, latest value of every tag, and the active alerts on each
    piece of equipment (worst kind first)."""
    now = ctx.reader.now()
    latest = _latest(ctx, now, [t["series_key"] for p in _hierarchy(ctx) for u in p["units"]
                                for e in u["equipment"] for t in e["tags"]])
    active = alerts(ctx, limit=100000)["alerts"]
    active = [a for a in active if a["active"]]
    by_eq: dict[str, list[dict]] = {}
    for a in active:
        if a["equipment"]:
            by_eq.setdefault(a["equipment"]["id"], []).append(
                {"id": a["id"], "kind": a["kind"], "severity": a["severity"], "message": a["message"]})
    order = ["fault", "control_loop", "upstream", "operator", "data_quality"]
    plants = []
    for pl in _hierarchy(ctx):
        units = []
        for u in pl["units"]:
            eqs = []
            for eq in u["equipment"]:
                tags = []
                for t in eq["tags"]:
                    r = latest.get(t["series_key"])
                    tags.append({**t, "value": None if r is None or pd.isna(r.value) else float(r.value),
                                 "quality": None if r is None else int(r.quality),
                                 "time": None if r is None else _ts(r.timestamp.to_pydatetime())})
                al = sorted(by_eq.get(eq["id"], []), key=lambda a: order.index(a["kind"]))
                by_id = {t["id"]: t for t in tags}
                comps = [{**c, "tags": [by_id[t["id"]] for t in c.get("tags") or [] if t["id"] in by_id]}
                         for c in eq.get("components") or []]
                eqs.append({**eq, "components": comps, "tags": tags, "alerts": al,
                            "status": al[0]["kind"] if al else "ok"})
            units.append({**u, "equipment": eqs})
        plants.append({**pl, "units": units})
    return {"plant_time": _ts(now), "sites": _sites(ctx), "plants": plants}


# ---------------------------------------------------------------- cases

def _case_detail(view, c: Node, full: bool) -> dict[str, Any]:
    nb = view.neighbors(c.id)
    eq = [n for e, n in nb if e.type is E.CONCERNS]
    fms = [{"id": n.id, "label": label(n), "confidence": e.props.get("confidence")}
           for e, n in nb if e.type is E.SUSPECTS]
    evidence = sorted((n for e, n in nb if e.type is E.OPENED and n.type is NodeType.ALERT),
                      key=lambda n: n.event_time)
    wos = [n for e, n in nb if e.type is E.SPAWNED]
    props_ = [n for e, n in nb if e.type is E.PROPOSED_FOR]
    p = c.props
    out = {"id": c.id, "title": p["title"], "status": p.get("status"), "summary": p.get("summary"),
           "opened_at": _ts(c.event_time), "closed_at": _ts(p.get("closed_at")),
           "confidence": c.provenance.confidence, "source": c.provenance.source.value,
           "actor": c.provenance.actor,
           "plant": parse_id(eq[0].id)[1] if eq else None,
           "equipment": [{"id": n.id, "label": label(n)} for n in eq],
           "suspected_failure_modes": sorted(fms, key=lambda f: -(f["confidence"] or 0)),
           "remaining_life": p.get("remaining_life"), "evidence_count": len(evidence)}
    if not full:
        return out
    out["evidence"] = [_alert_detail(view, a) for a in evidence]
    out["work_orders"] = [{**node_brief(n), "status": n.props.get("status")} for n in wos]
    out["proposals"] = [{**node_brief(n), "status": n.props.get("status"), "kind": n.props.get("kind")}
                        for n in props_]
    def _prov(n: Node) -> dict[str, Any]:
        return {"source": n.provenance.source.value, "actor": n.provenance.actor, "method": n.provenance.method}

    timeline = []
    for a in evidence:
        timeline.append({
            "time": _ts(a.event_time), "kind": "alert", "id": a.id, "text": a.props["message"],
            **_prov(a), "detector": a.props.get("detector"), "end_time": _ts(a.props.get("cleared_at")),
        })
    timeline.append({
        "time": _ts(c.event_time), "kind": "case_opened", "id": c.id, "text": p["title"], **_prov(c),
    })
    rl = p.get("remaining_life")
    if rl and rl.get("estimated_at"):
        timeline.append({"time": rl["estimated_at"], "kind": "remaining_life", "id": c.id,
                         "text": (f"Remaining life estimated: {rl['hours_left']:.0f} h to limit"
                                  if rl.get("hours_left") is not None else "Remaining life: not trending to limit"),
                         "source": c.provenance.source.value, "actor": c.provenance.actor})
    for n in wos:
        timeline.append({"time": _ts(n.event_time), "kind": "work_order", "id": n.id, "text": label(n), **_prov(n)})
        if n.props.get("closed_at"):
            timeline.append({"time": n.props["closed_at"], "kind": "work_order_closed", "id": n.id,
                             "text": n.props.get("finding") or "Work order closed", **_prov(n)})
    for n in props_:
        timeline.append({"time": _ts(n.event_time), "kind": "proposal", "id": n.id, "text": label(n), **_prov(n)})
    for a in evidence:
        if a.props.get("cleared_at"):
            timeline.append({
                "time": a.props["cleared_at"], "kind": "alert_cleared", "id": a.id, "text": "Alert cleared",
                **_prov(a), "detector": a.props.get("detector"),
                "end_time": _ts(a.props.get("cleared_at")),
            })
    if p.get("closed_at"):
        timeline.append({"time": p["closed_at"], "kind": "case_closed", "id": c.id, "text": "Case closed",
                         **_prov(c)})
    for t in timeline:
        t["time"] = _ts(t["time"])
    out["timeline"] = sorted(timeline, key=lambda t: t["time"] or "")
    return out


def cases(ctx: ToolContext, status: str | None = None) -> dict[str, Any]:
    view = ctx.view
    out = [_case_detail(view, c, full=False) for c in view.find_nodes(NodeType.CASE, limit=10000)]
    if status:
        out = [c for c in out if c["status"] == status]
    return {"plant_time": _ts(view.as_of()), "cases": sorted(out, key=lambda c: c["opened_at"], reverse=True)}


def case(ctx: ToolContext, case_id: str) -> dict[str, Any] | None:
    view = ctx.view
    c = view.get_node(case_id)
    if c is None or c.type is not NodeType.CASE:
        return None
    return {"plant_time": _ts(view.as_of()), **_case_detail(view, c, full=True)}


# ---------------------------------------------------------------- work orders and proposals

def work_orders(ctx: ToolContext) -> dict[str, Any]:
    view = ctx.view
    out = []
    for w in view.find_nodes(NodeType.WORK_ORDER, limit=10000):
        nb = view.neighbors(w.id)
        out.append({**node_brief(w), **{k: w.props.get(k) for k in
                                        ("title", "status", "priority", "description", "finding", "cost",
                                         "closed_at")},
                    "targets": [node_brief(n) for e, n in nb if e.type is E.TARGETS],
                    "case_id": next((n.id for e, n in nb if e.type is E.SPAWNED), None),
                    "source": w.provenance.source.value, "actor": w.provenance.actor})
    return {"plant_time": _ts(view.as_of()), "work_orders": sorted(out, key=lambda w: w["time"], reverse=True)}


def proposals(ctx: ToolContext, status: str | None = None) -> dict[str, Any]:
    """Every proposal visible at the clock. A pending one past `expires_at` shows as expired (approvals.py
    enforces expiry). The plant's handling of approved changes is copied in first (live mode)."""
    from agents import approvals
    approvals.sync_commands(ctx.conn)
    view = ctx.view
    now = view.as_of()
    out = []
    for n in view.find_nodes(NodeType.PROPOSAL, limit=10000):
        p = dict(n.props)
        exp = p.get("expires_at")
        if p.get("status") == "pending" and exp and datetime.fromisoformat(exp) <= now:
            p["status"] = "expired"
        nb = view.neighbors(n.id, direction="out")
        out.append({**node_brief(n), **p, "confidence": n.provenance.confidence,
                    "source": n.provenance.source.value, "actor": n.provenance.actor,
                    "case_id": next((m.id for e, m in nb if e.type is E.PROPOSED_FOR), None),
                    "work_order_id": next((m.id for e, m in nb if e.type is E.RESULTED_IN), None)})
    if status:
        out = [p for p in out if p["status"] == status]
    return {"plant_time": _ts(now), "proposals": sorted(out, key=lambda p: p["time"], reverse=True)}


# ---------------------------------------------------------------- graph

def graph(ctx: ToolContext, node_id: str, depth: int = 1) -> dict[str, Any] | None:
    sub = ctx.view.get_subgraph(node_id, max(1, min(depth, 3)))
    if not sub.nodes:
        return None
    return {"center": node_id,
            "nodes": [{**node_brief(n), "props": n.props, "source": n.provenance.source.value,
                       "actor": n.provenance.actor, "confidence": n.provenance.confidence}
                      for n in sub.nodes],
            "edges": [{"src": e.src, "dst": e.dst, "type": e.type.value, "props": e.props} for e in sub.edges]}


def nodes(ctx: ToolContext, node_type: str, plant: str | None = None) -> list[dict[str, Any]]:
    return [node_brief(n) for n in ctx.view.find_nodes(NodeType(node_type), plant=plant, limit=2000)]


# ---------------------------------------------------------------- documents

def documents(ctx: ToolContext, node_id: str | None = None) -> list[dict[str, Any]]:
    view = ctx.view
    out = []
    for d in view.find_nodes(NodeType.DOCUMENT, limit=5000):
        describes = [node_brief(n) for e, n in view.neighbors(d.id, [E.DESCRIBES], "out")]
        if node_id and node_id not in {x["id"] for x in describes}:
            continue
        out.append({**node_brief(d), **{k: d.props.get(k) for k in
                                        ("doc_type", "title", "revision", "status", "doc_date", "author")},
                    "describes": describes})
    return sorted(out, key=lambda d: (d["plant"] or "", d["doc_type"], d["id"]))


def document(ctx: ToolContext, doc_id: str) -> dict[str, Any] | None:
    view = ctx.view
    d = view.get_node(doc_id)
    if d is None or d.type is not NodeType.DOCUMENT:
        return None
    rows = ctx.conn.execute("SELECT seq, section, text, node_ids FROM chunks WHERE doc_id = %s ORDER BY seq",
                            (doc_id,)).fetchall()
    nb = view.neighbors(doc_id, [E.DESCRIBES, E.SUPERSEDES])
    return {**node_brief(d), **d.props,
            "describes": [node_brief(n) for e, n in nb if e.type is E.DESCRIBES and e.src == doc_id],
            "supersedes": [node_brief(n) for e, n in nb if e.type is E.SUPERSEDES and e.src == doc_id],
            "superseded_by": [node_brief(n) for e, n in nb if e.type is E.SUPERSEDES and e.dst == doc_id],
            "chunks": [{"seq": r["seq"], "section": r["section"], "text": r["text"],
                        "node_ids": list(r["node_ids"])} for r in rows]}


def search(ctx: ToolContext, q: str, node_id: str | None = None, k: int = 8) -> list[dict[str, Any]]:
    from knowledge.search import search_documents
    hits = search_documents(ctx.conn, ctx.view, q, k=k, node_ids=[node_id] if node_id else None)
    return [h.model_dump() for h in hits]


# ---------------------------------------------------------------- analytics (pack tuning)

# Detector job names written onto alerts → pack analytics section they tune.
_DETECTOR_SECTION = {
    "baseline": "baseline",
    "data_quality": "data_quality",
    "control_loop": "control_loop",
    "matching": "cases",
    "explain": "explain",
    "signature_match": "cases",
    "upstream_attribution": "explain",
}

_DETECTOR_HELP = {
    "baseline": "Baseline deviation on process tags (z-score sustain / clear).",
    "data_quality": "Outages, stuck values and spikes on measurements.",
    "control_loop": "Saturation, oscillation and valve-tracking on controllers.",
    "matching": "Failure-mode signature matching that opens or joins cases.",
    "explain": "Operator-action and feeding-plant attribution of alerts.",
    "signature_match": "Failure-mode signature matching that opens or joins cases.",
    "upstream_attribution": "Operator-action and feeding-plant attribution of alerts.",
}


def pack_dir() -> Path:
    p = Path(os.environ.get("PLANTMIND_PACK", "packs/ammonia_urea"))
    return p if p.is_absolute() else ROOT / p


def _jsonable(v: Any) -> Any:
    if isinstance(v, timedelta):
        sec = int(v.total_seconds())
        if sec % 86400 == 0:
            return f"{sec // 86400}d"
        if sec % 3600 == 0:
            return f"{sec // 3600}h"
        if sec % 60 == 0:
            return f"{sec // 60}min"
        return f"{sec}s"
    if isinstance(v, dict):
        return {k: _jsonable(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_jsonable(x) for x in v]
    return v


def _override_path(plant: str, detector: str) -> Path:
    section = _DETECTOR_SECTION.get(detector, detector)
    return ROOT / "var" / "analytics_overrides" / f"{plant}__{section}.json"


def _load_overrides(plant: str, detector: str) -> dict[str, Any]:
    path = _override_path(plant, detector)
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def analytics_detector(plant: str, detector: str) -> dict[str, Any] | None:
    """Pack analytics settings for one detector job on a plant (for the alert-detail edit panel)."""
    pack = load_pack(pack_dir())
    codes = {p.code for p in pack.manifest.plants}
    # Short demo aliases (e.g. mock URE) map onto pack plant codes.
    if plant not in codes:
        aliases = {"URE": "UREA"}
        plant = aliases.get(plant, plant)
    if plant not in codes:
        return None
    section = _DETECTOR_SECTION.get(detector, detector)
    settings: PlantAnalytics = analytics_settings(pack, plant)
    blob = settings.model_dump(mode="python")
    base = _jsonable(blob.get(section) or {})
    if not isinstance(base, dict):
        base = {}
    over = _load_overrides(plant, detector)
    # Flat editable scalars only (skip nested by_class etc.).
    fields = {k: v for k, v in {**base, **over}.items() if not isinstance(v, (dict, list))}
    return {
        "plant": plant,
        "detector": detector,
        "section": section,
        "help": _DETECTOR_HELP.get(detector) or _DETECTOR_HELP.get(section),
        "pack": pack.name,
        "pack_path": str(pack.root / "pack.yaml"),
        "fields": fields,
        "overrides": sorted(over),
    }


def save_analytics_detector(plant: str, detector: str, fields: dict[str, Any]) -> dict[str, Any] | None:
    """Persist session-visible overrides for a detector section (demo edit; pack YAML stays the source of truth
    until a retune is applied upstream). Nested objects are rejected."""
    cur = analytics_detector(plant, detector)
    if cur is None:
        return None
    clean: dict[str, Any] = {}
    for k, v in fields.items():
        if k not in cur["fields"]:
            continue
        if isinstance(v, (dict, list)):
            continue
        clean[k] = v
    path = _override_path(plant, detector)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(clean, indent=2, sort_keys=True) + "\n")
    return analytics_detector(plant, detector)


def kpis(ctx: ToolContext, hours: float = 72) -> dict[str, Any]:
    """Each pack KPI on hourly means of good values, over the window ending at the clock."""
    pack = load_pack(pack_dir())
    r = ctx.reader
    now = r.now()
    refs = {k.id: kpi_tags(k) for k in pack.kpis.kpis}
    keys = sorted({f"{pl}:{t}" for v in refs.values() for pl, t in v})
    df = r.query(keys, start=now - timedelta(hours=hours), resample="1h") if keys else pd.DataFrame()
    wide = df.pivot(index="timestamp", columns="series_key", values="value") if len(df) else pd.DataFrame()
    out = []
    for k in pack.kpis.kpis:
        series = []
        for ts, row in wide.iterrows():
            v = evaluate_kpi(k, {(pl, t): row.get(f"{pl}:{t}", math.nan) for pl, t in refs[k.id]})
            if not math.isnan(v):
                series.append((_ts(ts.to_pydatetime()), round(v, 4)))
        out.append({"id": k.id, "plant": k.plant, "name": k.name, "description": k.description,
                    "category": k.category.value, "units": k.units, "better": k.better.value, "target": k.target,
                    "value": series[-1][1] if series else None, "series": series})
    return {"plant_time": _ts(now), "kpis": out}


# ---------------------------------------------------------------- jump targets for the time machine

def next_record_time(ctx: ToolContext, target: str) -> datetime | None:
    """Plant time of the next record of a kind after the session clock, for 'jump to next ...'. Reads shared
    records up to the data's latest time but returns only a time, never the record. With none ahead (always the
    case on a live clock) it returns the most recent one, so the jump rewinds to it."""
    now = ctx.reader.now()
    _, end = run_window(ctx.conn)
    view = PostgresGraph(ctx.conn).view(as_of=end)
    if target == "case":
        cands = view.find_nodes(NodeType.CASE, limit=100000)
    else:
        cands = [a for a in view.find_nodes(NodeType.ALERT, limit=100000)
                 if target == "alert" or alert_kind(a.props) == target]
    ahead = [n.event_time for n in cands if n.event_time > now]
    if ahead:
        return min(ahead)
    past = [n.event_time for n in cands if n.event_time <= now]
    return max(past) if past else None
