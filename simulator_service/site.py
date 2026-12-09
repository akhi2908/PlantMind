"""One command for the whole site: load every plant's run (one time shift), load the pack into the graph, run
analytics.

    python -m simulator_service.site packs/ammonia_urea [--demo-start 2026-12-01] [--no-analytics]
    python -m simulator_service.site packs/ammonia_urea --live      # a live database: registry and documents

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


def live_tag_specs(conn) -> dict:
    """{plant: {tag: TagSpec}} from the tag dictionary the live simulator wrote (it can grow with an upgrade)."""
    from shared.schema.timeseries import TagSpec
    out: dict[str, dict] = {}
    for r in conn.execute("SELECT * FROM ts_tags ORDER BY series_key").fetchall():
        out.setdefault(r["plant"], {})[r["tag"]] = TagSpec(
            tag=r["tag"], description=r["description"], units=r["units"], range_lo=r["range_lo"],
            range_hi=r["range_hi"], instrument_class=r["instrument_class"], role=r["role"], loop=r["loop"],
            dcs_node=r["dcs_node"])
    return out


def build_live_site(conn, pack, documents: bool = True) -> dict:
    """A live database: the pack into the graph, with the tag dictionary the simulator wrote, and the documents.
    The time series come from the live simulator; live analytics run on their own schedule (analytics.live)."""
    from knowledge.graph import PostgresGraph
    from knowledge.ingest.registry import ingest_pack

    specs = live_tag_specs(conn)
    if not specs:
        raise SystemExit("no live data yet: start the simulator first (docker compose --profile live up -d)")
    g = PostgresGraph(conn)
    out = {"graph": ingest_pack(g, pack, specs)}
    if documents:
        from knowledge.ingest.documents import ingest_documents
        out["documents"] = ingest_documents(g, conn, pack.root / "documents")
    return out


def main() -> None:
    from shared.db import connect, ensure_database, migrate
    from shared.packs import load_pack

    ap = argparse.ArgumentParser()
    ap.add_argument("pack")
    ap.add_argument("--demo-start", type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    ap.add_argument("--no-analytics", action="store_true")
    ap.add_argument("--live", action="store_true", help="a live database: registry and documents only")
    a = ap.parse_args()
    t0 = time.time()
    ensure_database()
    with connect() as conn:
        migrate(conn)
        if a.live:
            print(build_live_site(conn, load_pack(a.pack)), f"done in {time.time() - t0:.0f} s")
            return
        out = build_site(conn, load_pack(a.pack), a.demo_start, analytics=not a.no_analytics)
    print(f"shift {out['shift']}; points {out['points']}; graph {out['graph']}")
    for plant, c in out.get("analytics", {}).items():
        print(plant, c)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
