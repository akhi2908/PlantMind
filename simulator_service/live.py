"""Live mode: ProcessSimulator's engine writes straight into TimescaleDB through PlantMind's writer.

The engine (`plantsim.live.LiveSite`) runs in its own container with its own output folder, which holds the answer
key, the checkpoint and the site file: nothing here opens them, and PlantMind's other services only see the
database. This module is the writer the engine calls (the four methods of ProcessSimulator's writer interface; see
`SQLiteWriter` in `plantsim/live.py`), the inbox it reads approved changes from (`pending`, `mark`,
`handled_after`, over `plant_commands`; see `SQLiteInbox`), and the start script that runs the engine with both.

    python -m simulator_service.live <site file> --out <output folder> [--fresh | --upgrade] [--backfill-days N]

Tags arrive prefixed (`<plant>:<tag>`, the same as `series_key`); loops and DCS nodes are stored without the
prefix, as in batch tag dictionaries. Timestamps are real UTC, so there is no time shift. Each write is one transaction and moves the live runs' `end_ts`, which live session clocks follow.
"""
from __future__ import annotations

import argparse
import math
import signal
from datetime import datetime, timezone

import psycopg

from shared.schema.nodes import TagRole

SOURCE = "live"


def _ts(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)


def _clean(v):
    """The engine's tag table may carry '' or NaN for missing values."""
    if v is None or v == "" or (isinstance(v, float) and math.isnan(v)):
        return None
    return v


class TimescaleWriter:
    """The engine's writer: `open`, `write`, `rollback`, `close`."""

    def __init__(self, conn: psycopg.Connection):
        self.conn = conn
        self.plants: list[str] = []

    # ---------------------------------------------------------------- engine interface
    def open(self, tags, site, start_ms, fresh):
        """tags: DataFrame with the store's tag columns (prefixed names); site: the site record; fresh: start
        empty, else continue (tags new to the database are added and tag details updated)."""
        rows = []
        for r in tags.to_dict("records"):
            plant, tag = str(r["tag"]).split(":", 1)
            local = lambda v: v.split(":", 1)[1] if isinstance(v, str) and v.startswith(f"{plant}:") else v  # noqa: E731
            rows.append((r["tag"], plant, tag, _clean(r.get("description")) or "", str(_clean(r.get("units")) or ""),
                         _clean(r.get("range_lo")), _clean(r.get("range_hi")), _clean(r.get("instrument_class")),
                         TagRole(r["role"]).value, local(_clean(r.get("loop"))), local(_clean(r.get("dcs_node")))))
        self.plants = sorted({row[1] for row in rows})
        start = _ts(start_ms)
        with self.conn.transaction():
            if fresh:
                self._clear()
            with self.conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO ts_tags (series_key, plant, tag, description, units, range_lo, range_hi, "
                    "instrument_class, role, loop, dcs_node) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                    "ON CONFLICT (series_key) DO UPDATE SET plant = EXCLUDED.plant, tag = EXCLUDED.tag, "
                    "description = EXCLUDED.description, units = EXCLUDED.units, range_lo = EXCLUDED.range_lo, "
                    "range_hi = EXCLUDED.range_hi, instrument_class = EXCLUDED.instrument_class, "
                    "role = EXCLUDED.role, loop = EXCLUDED.loop, dcs_node = EXCLUDED.dcs_node", rows)
                name = (site or {}).get("name") or "site"
                cur.executemany(
                    "INSERT INTO runs (plant, source, original_start, shift, start_ts, end_ts, kind) "
                    "VALUES (%s, %s, %s, interval '0', %s, %s, 'live') ON CONFLICT (plant) DO UPDATE SET "
                    "source = EXCLUDED.source, kind = 'live', loaded_at = now()",
                    [(p, f"{SOURCE}:{name}", start, start, start) for p in self.plants])

    def write(self, points, snapshot, journal, now_ms, phase):
        """One transaction. points and snapshot: [(tag, ts_ms, value or None, quality)]; journal: [(ts_ms, tag,
        previous, value, user, note)]; now_ms: the time of the latest scan."""
        with self.conn.transaction():
            if points:
                with self.conn.cursor().copy("COPY ts_points (series_key, ts, value, quality) FROM STDIN") as cp:
                    for tag, ms, value, quality in points:
                        cp.write_row((tag, _ts(ms), value, quality))
            with self.conn.cursor() as cur:
                if snapshot:
                    cur.executemany(
                        "INSERT INTO ts_snapshot (series_key, ts, value, quality) VALUES (%s,%s,%s,%s) "
                        "ON CONFLICT (series_key) DO UPDATE SET ts = EXCLUDED.ts, value = EXCLUDED.value, "
                        "quality = EXCLUDED.quality",
                        [(tag, _ts(ms), value, quality) for tag, ms, value, quality in snapshot])
                if journal:
                    cur.executemany(
                        "INSERT INTO ts_journal (ts, series_key, previous, value, user_name, note) "
                        "VALUES (%s,%s,%s,%s,%s,%s)",
                        [(_ts(ms), tag, prev, value, user, note or "")
                         for ms, tag, prev, value, user, note in journal])
            self._set_end(now_ms)

    def rollback(self, after_ms):
        """Delete everything after `after_ms` (the engine rewrites it), so a restart leaves no duplicates."""
        t = _ts(after_ms)
        with self.conn.transaction():
            self.conn.execute("DELETE FROM ts_points WHERE ts > %s AND split_part(series_key, ':', 1) = ANY(%s)",
                              (t, self.plants))
            self.conn.execute("DELETE FROM ts_snapshot WHERE ts > %s AND split_part(series_key, ':', 1) = ANY(%s)",
                              (t, self.plants))
            self.conn.execute("DELETE FROM ts_journal WHERE ts > %s", (t,))
            self._set_end(after_ms)

    def close(self):
        pass                                   # the connection belongs to the caller

    # ---------------------------------------------------------------- helpers
    def _set_end(self, ms: int) -> None:
        self.conn.execute("UPDATE runs SET end_ts = GREATEST(start_ts, %s) WHERE kind = 'live' AND plant = ANY(%s)",
                          (_ts(ms), self.plants))

    def _clear(self) -> None:
        """A fresh start: the live plants' time series, journal and runs go."""
        for table in ("ts_points", "ts_snapshot"):
            self.conn.execute(f"DELETE FROM {table} WHERE split_part(series_key, ':', 1) = ANY(%s)", (self.plants,))
        self.conn.execute("DELETE FROM ts_journal")
        self.conn.execute("DELETE FROM ts_tags WHERE plant = ANY(%s)", (self.plants,))
        self.conn.execute("DELETE FROM runs WHERE plant = ANY(%s)", (self.plants,))


class CommandInbox:
    """The engine's inbox over `plant_commands`, which approvals fill (agents/approvals.py). The engine applies each
    pending command at its next scan and marks it applied or rejected, with the plant time and a reason."""

    def __init__(self, conn: psycopg.Connection):
        self.conn = conn

    def pending(self):
        """[(id, tag, value, user, note)] in submission order."""
        return [tuple(r.values()) for r in self.conn.execute(
            "SELECT id, series_key, value, user_name, note FROM plant_commands WHERE status = 'pending' ORDER BY id")]

    def mark(self, cid, status, handled_ms, reason=None):
        self.conn.execute("UPDATE plant_commands SET status = %s, handled_at = %s, reason = %s WHERE id = %s",
                          (status, _ts(handled_ms), reason, cid))

    def handled_after(self, ms):
        """Commands handled after `ms`: [(id, handled_ms, tag, value, user, note)], replayed after a restart."""
        return [tuple(r.values()) for r in self.conn.execute(
            "SELECT id, (extract(epoch FROM handled_at) * 1000)::bigint, series_key, value, user_name, note "
            "FROM plant_commands WHERE status <> 'pending' AND handled_at > %s ORDER BY handled_at, id", (_ts(ms),))]


def main() -> None:
    from plantsim.live import LiveSite

    from shared.db import apply_live_policies, connect, ensure_database, migrate

    ap = argparse.ArgumentParser(description="Run the live site, writing into PlantMind's database.")
    ap.add_argument("site", help="the simulator's site file (passed to the engine, never read here)")
    ap.add_argument("--out", required=True, help="the engine's output folder (its own volume)")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--upgrade", action="store_true")
    ap.add_argument("--backfill-days", type=float)
    ap.add_argument("--start")
    ap.add_argument("--until")
    a = ap.parse_args()

    ensure_database()
    stopping = []
    for sig in (signal.SIGINT, signal.SIGTERM):        # finish the current scan, write and checkpoint
        signal.signal(sig, lambda *_: stopping.append(True))
    with connect() as conn:
        migrate(conn)
        apply_live_policies(conn)
        writer = TimescaleWriter(conn)
        site = LiveSite(a.site, a.out, writer=writer, inbox=CommandInbox(conn), fresh=a.fresh, upgrade=a.upgrade,
                        backfill_days=a.backfill_days, start=a.start)
        site.run(until=a.until, stop=lambda: bool(stopping))


if __name__ == "__main__":
    main()
