"""Live analytics: run detection on a live database as data arrives, on a schedule.

Detection stays causal and works in segments, one per baseline version (`analytics_baselines`):
- version 1 learns from the first `first_baseline` of live data (the simulator keeps it free of faults);
- every `refresh` a new version learns from the previous `learn` period, leaving out times with alerts or cases
  (padded by `exclude_pad`) and the hours after simulator upgrades, so a baseline doesn't go stale over months.

Each run re-detects the current segment (its learning period plus everything since its `valid_from`, at most about
two months of data) and reconciles with the records already written: alerts and cases keep their ids and are
updated in place (an alert clears, a case closes or takes new alerts), new ones are added. Records of earlier
segments stay as they were, except alerts still active at a refresh, which carry over. Remaining life is still
estimated once, when a case opens.

    python -m analytics.live packs/<pack> [--once]
"""
from __future__ import annotations

import argparse
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

import psycopg
from psycopg.types.json import Jsonb

from analytics.config import configs_for_live
from analytics.data import BaseWindow
from analytics.run import Segment, analyse, plant_of, seams
from knowledge.graph import Graph, PostgresGraph
from shared.data.clock import live_lag, run_window
from shared.data.timeseries import TimeSeriesReader
from shared.schema import NodeType

METHOD = "live baselines v1"


@dataclass(frozen=True)
class LiveConfig:
    first_baseline: timedelta = timedelta(days=7)
    refresh: timedelta = timedelta(days=30)
    learn: timedelta = timedelta(days=30)
    exclude_pad: timedelta = timedelta(hours=12)
    every: timedelta = timedelta(minutes=10)
    min_deviation_frac: float = 0.0

    @classmethod
    def for_pack(cls, pack) -> "LiveConfig":
        s = pack.manifest.analytics.live.model_dump(exclude_none=True) if pack is not None else {}
        return replace(cls(), **s)


def is_live(conn: psycopg.Connection) -> bool:
    return conn.execute("SELECT EXISTS (SELECT 1 FROM runs WHERE kind = 'live') AS live").fetchone()["live"]


def versions(conn: psycopg.Connection) -> list[dict]:
    return conn.execute("SELECT * FROM analytics_baselines ORDER BY version").fetchall()


def _intervals(rows) -> list[list[str]]:
    return [[a.isoformat(), b.isoformat()] for a, b in rows]


def _exclusions(graph: Graph, plants: list[str], start: datetime, end: datetime, seam_times: list[datetime],
                cfg: LiveConfig, quiet: timedelta) -> dict[str, list[list[str]]]:
    """Per plant: times with alerts or cases (padded before), and the hours after upgrade seams, in [start, end)."""
    view = graph.view(as_of=end)
    records = [(plant_of(view, n), n, k) for t, k in ((NodeType.ALERT, "cleared_at"), (NodeType.CASE, "closed_at"))
               for n in view.find_nodes(t, limit=100000)]
    out = {}
    for p in plants:
        spans = [(s, s + quiet) for s in seam_times if start - quiet <= s < end]
        for plant, n, until_key in records:
            if plant == p:
                a = n.event_time - cfg.exclude_pad
                b = n.props.get(until_key)
                b = datetime.fromisoformat(b) if isinstance(b, str) else (b or end)
                if b > start and a < end:
                    spans.append((max(a, start), min(b, end)))
        out[p] = _intervals(sorted(spans))
    return out


def _windows(v: dict) -> dict[str, BaseWindow]:
    ex = v["exclude"] or {}
    plants = ex.keys()
    return {p: BaseWindow(v["learn_start"], v["valid_from"],
                          tuple((datetime.fromisoformat(a), datetime.fromisoformat(b)) for a, b in ex[p]))
            for p in plants}


def run_live(conn: psycopg.Connection, graph: Graph, pack=None, cfg: LiveConfig | None = None,
             as_of: datetime | None = None) -> dict:
    """Bring live analytics up to `as_of` (default: the latest data). Returns what was done."""
    cfg = cfg or LiveConfig.for_pack(pack)
    start, end = run_window(conn)
    end = min(end, as_of) if as_of else end
    if end - start < cfg.first_baseline:
        return {"waiting": f"baseline needs {cfg.first_baseline} of data, have {end - start}"}
    cfgs = configs_for_live(conn, pack)
    if cfg.min_deviation_frac:
        cfgs = {p: replace(c, baseline=replace(c.baseline, min_deviation_frac=cfg.min_deviation_frac))
                for p, c in cfgs.items()}
    plants = sorted(cfgs)
    quiet = max(c.alerts.seam_quiet for c in cfgs.values())
    seam_times = seams(TimeSeriesReader(conn, as_of=end))
    vs = versions(conn)
    if not vs:
        vf = start + cfg.first_baseline
        ex = _exclusions(graph, plants, start, vf, seam_times, cfg, quiet)
        conn.execute("INSERT INTO analytics_baselines (version, valid_from, learn_start, exclude, method) "
                     "VALUES (1, %s, %s, %s, %s)", (vf, start, Jsonb(ex), METHOD))
        vs = versions(conn)
    done = {"segments": []}
    while True:
        v = vs[-1]
        nxt = v["valid_from"] + cfg.refresh
        seg_end = min(nxt, end)
        seg = Segment(start=v["valid_from"], load_from=v["learn_start"], windows=_windows(v))
        counts = analyse(conn, graph, cfgs, None, as_of=seg_end, segment=seg)
        done["segments"].append({"version": v["version"], "until": seg_end.isoformat(), "counts": counts})
        if end < nxt:
            break
        learn_start = nxt - cfg.learn
        ex = _exclusions(graph, plants, learn_start, nxt, seam_times, cfg, quiet)
        conn.execute("INSERT INTO analytics_baselines (version, valid_from, learn_start, exclude, method) "
                     "VALUES (%s, %s, %s, %s, %s)", (v["version"] + 1, nxt, learn_start, Jsonb(ex), METHOD))
        vs = versions(conn)
    return done


def main() -> None:
    from shared.db import connect, migrate
    from shared.packs import load_pack

    ap = argparse.ArgumentParser(description="Run analytics on a live database, on a schedule.")
    ap.add_argument("pack")
    ap.add_argument("--once", action="store_true", help="one run, then exit")
    a = ap.parse_args()
    pack = load_pack(a.pack)
    cfg = LiveConfig.for_pack(pack)
    with connect() as conn:
        migrate(conn)
        while not is_live(conn):              # the simulator writes the first hour of history within seconds
            print("waiting for live data", flush=True)
            time.sleep(30)
        if not conn.execute("SELECT EXISTS (SELECT 1 FROM nodes WHERE type = 'tag') AS t").fetchone()["t"]:
            from simulator_service.site import build_live_site
            print("first start: registry and documents into the graph", build_live_site(conn, pack), flush=True)
        while True:
            t0 = time.time()
            if behind := live_lag(conn):      # backfill or catch-up still running: leave it the CPU
                print(f"{datetime.now():%H:%M:%S} waiting: the simulator is {behind} behind real time", flush=True)
                time.sleep(60)
                continue
            out = run_live(conn, PostgresGraph(conn), pack, cfg)
            last = out.get("segments", [{}])[-1]
            print(f"{datetime.now():%H:%M:%S} {out.get('waiting') or last} ({time.time() - t0:.0f} s)", flush=True)
            if a.once:
                break
            time.sleep(max(0.0, cfg.every.total_seconds() - (time.time() - t0)))


if __name__ == "__main__":
    main()
