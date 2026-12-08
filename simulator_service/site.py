"""One command for the whole site: load every plant's run (one time shift), load the pack into the graph, run
analytics.

    python -m simulator_service.site packs/ammonia_urea [--demo-start 2026-12-01] [--no-analytics]

Each step talks only to the database (writer -> time series, ingest -> graph, analytics -> graph), so the services
stay independent; this is just the order they run in on a fresh database.
"""
from __future__ import annotations

import argparse
import time
from datetime import date, datetime, timezone


def build_site(conn, pack, demo_start: date, analytics: bool = True) -> dict:
    from analytics import run as analytics_run
    from knowledge.graph import PostgresGraph
    from knowledge.ingest.registry import ingest_pack
    from simulator_service.writer import load_site, open_site_runs

    runs = open_site_runs(pack)
    shift = load_site(conn, runs, demo_start)
    g = PostgresGraph(conn)
    analytics_run.clear(g)
    graph_counts = ingest_pack(g, pack, {p: {t.tag: t for t in r.tags} for p, r in runs.items()})
    out = {"shift": shift, "points": {p: len(r.points) for p, r in runs.items()}, "graph": graph_counts}
    if analytics:
        out["analytics"] = analytics_run.run_site(conn, g, pack=pack)
    return out


def main() -> None:
    from shared.db import connect, ensure_database, migrate
    from shared.packs import load_pack

    ap = argparse.ArgumentParser()
    ap.add_argument("pack")
    ap.add_argument("--demo-start", type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    ap.add_argument("--no-analytics", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    ensure_database()
    with connect() as conn:
        migrate(conn)
        out = build_site(conn, load_pack(a.pack), a.demo_start, analytics=not a.no_analytics)
    print(f"shift {out['shift']}; points {out['points']}; graph {out['graph']}")
    for plant, c in out.get("analytics", {}).items():
        print(plant, c)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
