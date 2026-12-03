"""Load a recorded run into TimescaleDB, time-shifted to demo time.

Every plant of a site must be loaded with the same `demo_start`, so coupled plants stay aligned. The shift is
whole days (`demo_start` minus the run's start day), which keeps time-of-day patterns intact.

    python -m simulator_service.writer packs/ammonia_urea [--demo-start 2026-12-01]
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta, timezone

import psycopg

from shared.schema.ids import series_key
from simulator_service.adapters.base import RunData


def shift_for(run_start: datetime, demo_start: date) -> timedelta:
    return datetime.combine(demo_start, time(), timezone.utc) - datetime.combine(run_start.date(), time(),
                                                                                  timezone.utc)


def load_run(conn: psycopg.Connection, plant: str, run: RunData, demo_start: date) -> timedelta:
    shift = shift_for(run.start, demo_start)
    with conn.transaction():
        conn.execute("DELETE FROM ts_points WHERE series_key LIKE %s", (f"{plant}:%",))
        conn.execute("DELETE FROM ts_tags WHERE plant = %s", (plant,))
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO ts_tags (series_key, plant, tag, description, units, range_lo, range_hi, "
                "instrument_class, role, loop, dcs_node) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                [(series_key(plant, t.tag), plant, t.tag, t.description, t.units, t.range_lo, t.range_hi,
                  t.instrument_class, t.role.value, t.loop, t.dcs_node) for t in run.tags])
        pts = run.points
        keys = (plant + ":" + pts["tag"].astype(str)).tolist()
        stamps = (pts["timestamp"] + shift).tolist()
        values = pts["value"].where(pts["value"].notna(), None).tolist()
        quality = pts["quality"].astype(int).tolist()
        with conn.cursor().copy("COPY ts_points (series_key, ts, value, quality) FROM STDIN") as copy:
            for row in zip(keys, stamps, values, quality):
                copy.write_row(row)
        conn.execute(
            "INSERT INTO runs (plant, source, original_start, shift, start_ts, end_ts) VALUES (%s,%s,%s,%s,%s,%s) "
            "ON CONFLICT (plant) DO UPDATE SET source = EXCLUDED.source, original_start = EXCLUDED.original_start, "
            "shift = EXCLUDED.shift, start_ts = EXCLUDED.start_ts, end_ts = EXCLUDED.end_ts, loaded_at = now()",
            (plant, run.source, run.start, shift, run.start + shift, run.end + shift))
    return shift


def main() -> None:
    from shared.db import connect, migrate
    from shared.packs import load_pack
    from simulator_service.adapters.plantsim import ADAPTERS

    ap = argparse.ArgumentParser()
    ap.add_argument("pack")
    ap.add_argument("--demo-start", type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    a = ap.parse_args()
    pack = load_pack(a.pack)
    with connect() as conn:
        migrate(conn)
        for p in pack.manifest.plants:
            run = ADAPTERS[p.adapter].open_run(pack.run_dir(p.code))
            shift = load_run(conn, p.code, run, a.demo_start)
            print(f"{p.code}: {len(run.points)} points, shifted by {shift}")


if __name__ == "__main__":
    main()
