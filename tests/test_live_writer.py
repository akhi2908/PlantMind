"""The live writer (contract 4, live mode): the engine's four calls into TimescaleDB, read back through the
clock-capped read API. A second, local test runs ProcessSimulator's real engine with the writer for a short
history (skipped without the simulator's live site file)."""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from shared.data import clock
from shared.data.timeseries import TimeSeriesReader
from simulator_service.live import TimescaleWriter
from simulator_service.writer import load_run
from .conftest import DEMO_START, synthetic_run

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SITE = ROOT.parent / "ProcessSimulator" / "UreaSim" / "sites" / "live.yaml"

COLS = ["tag", "description", "units", "range_lo", "range_hi", "role", "loop", "dcs_node", "instrument_class"]


def _tags(*extra):
    rows = [("P1:TI-1", "test temperature", "degC", 0.0, 100.0, "IND", "", "P1:NODE-A", "thermocouple"),
            ("P1:XIC-1.SP", "test setpoint", "-", 0.0, 100.0, "SP", "P1:XIC-1", "P1:NODE-A", ""),
            ("P2:FI-1", "test flow", "t/h", 0.0, 10.0, "PV", float("nan"), "", "")] + list(extra)
    return pd.DataFrame(rows, columns=COLS)


def _ms(t: datetime) -> int:
    return int(t.timestamp() * 1000)


T0 = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=3)


def _block(w, k0, k1, journal=()):
    """Scans k0..k1-1 (one a minute): TI-1 ramps, archived up to the scan before the last; the last is the snapshot."""
    pts = [("P1:TI-1", _ms(T0 + timedelta(minutes=k)), float(k), 0) for k in range(k0, k1 - 1)]
    snap = [("P1:TI-1", _ms(T0 + timedelta(minutes=k1 - 1)), float(k1 - 1), 0),
            ("P2:FI-1", _ms(T0 + timedelta(minutes=k1 - 1)), None, 2)]
    w.write(pts, snap, list(journal), _ms(T0 + timedelta(minutes=k1 - 1)), "backfill")


def test_write_read_rollback(conn):
    w = TimescaleWriter(conn)
    w.open(_tags(), {"name": "test site"}, _ms(T0), fresh=True)
    assert w.plants == ["P1", "P2"]
    tags = conn.execute("SELECT * FROM ts_tags ORDER BY series_key").fetchall()
    assert [t["series_key"] for t in tags] == ["P1:TI-1", "P1:XIC-1.SP", "P2:FI-1"]
    assert tags[0]["instrument_class"] == "thermocouple" and tags[0]["loop"] is None
    assert tags[2]["loop"] is None and tags[2]["dcs_node"] is None

    _block(w, 0, 60)
    _block(w, 60, 120, journal=[(_ms(T0 + timedelta(minutes=90)), "P1:XIC-1.SP", 50.0, 55.0, "operator", ""),
                                (_ms(T0 + timedelta(minutes=100)), "SITE", None, None, "system", "upgrade")])
    runs = conn.execute("SELECT * FROM runs ORDER BY plant").fetchall()
    assert {r["kind"] for r in runs} == {"live"} and {r["shift"] for r in runs} == {timedelta(0)}
    assert runs[0]["end_ts"] == T0 + timedelta(minutes=119)

    # the snapshot ends the trend; archived points from earlier blocks are kept
    r = TimeSeriesReader(conn, as_of=T0 + timedelta(minutes=119))
    q = r.query("P1:TI-1")
    assert q["timestamp"].iloc[-1] == T0 + timedelta(minutes=119) and q["value"].iloc[-1] == 119.0
    assert len(q) == 59 + 59 + 1
    latest = r.latest().set_index("series_key")
    assert latest.loc["P1:TI-1", "value"] == 119.0 and latest.loc["P2:FI-1", "quality"] == 2
    # a cap before the snapshot hides it
    assert TimeSeriesReader(conn, as_of=T0 + timedelta(minutes=110)).query("P1:TI-1")["value"].max() == 110.0
    assert r.query("P1:TI-1", resample="1min")["value"].iloc[-1] == 119.0      # the snapshot counts
    j = r.journal()
    assert list(j["user"]) == ["operator", "system"] and list(j["series_key"]) == ["P1:XIC-1.SP", "SITE"]
    assert len(TimeSeriesReader(conn, as_of=T0 + timedelta(minutes=95)).journal()) == 1

    # a restart rolls back the last half hour; the engine rewrites it without duplicates
    w.rollback(_ms(T0 + timedelta(minutes=89)))
    assert conn.execute("SELECT max(ts) m FROM ts_points").fetchone()["m"] == T0 + timedelta(minutes=89)
    assert conn.execute("SELECT count(*) n FROM ts_snapshot").fetchone()["n"] == 0
    assert conn.execute("SELECT count(*) n FROM ts_journal").fetchone()["n"] == 0
    assert conn.execute("SELECT min(end_ts) e FROM runs").fetchone()["e"] == T0 + timedelta(minutes=89)
    _block(w, 90, 120)
    assert len(TimeSeriesReader(conn, as_of=T0 + timedelta(minutes=119)).query("P1:TI-1")) == 59 + 59 + 1


def test_live_session_follows_writes(conn):
    w = TimescaleWriter(conn)
    w.open(_tags(), {"name": "test site"}, _ms(T0), fresh=True)
    _block(w, 0, 30)
    sid = clock.create_session(conn, "u1")                  # live by default
    assert clock.now(conn, sid) == T0 + timedelta(minutes=29)
    _block(w, 30, 60)
    assert clock.now(conn, sid) == T0 + timedelta(minutes=59)


def test_reopen_adds_tags_and_keeps_history(conn):
    w = TimescaleWriter(conn)
    w.open(_tags(), {"name": "test site"}, _ms(T0), fresh=True)
    _block(w, 0, 30)
    upgraded = _tags(("P2:FI-2", "new flow", "t/h", 0.0, 50.0, "PV", "", "", "orifice"))
    upgraded.loc[0, "description"] = "renamed temperature"
    w2 = TimescaleWriter(conn)
    w2.open(upgraded, {"name": "test site"}, _ms(T0), fresh=False)
    tags = {t["series_key"]: t for t in conn.execute("SELECT * FROM ts_tags").fetchall()}
    assert "P2:FI-2" in tags and tags["P1:TI-1"]["description"] == "renamed temperature"
    assert conn.execute("SELECT count(*) n FROM ts_points").fetchone()["n"] == 29
    assert conn.execute("SELECT min(start_ts) s FROM runs").fetchone()["s"] == T0
    w2.open(upgraded, {"name": "test site"}, _ms(T0), fresh=True)
    assert conn.execute("SELECT count(*) n FROM ts_points").fetchone()["n"] == 0


def test_batch_reads_unchanged_without_snapshot(conn):
    """Batch data has no snapshot: reads are the archived points only."""
    run = synthetic_run(days=1)
    shift = load_run(conn, "TST", run, DEMO_START)
    r = TimeSeriesReader(conn, as_of=run.end + shift)
    assert len(r.query("TST:TI-1")) == (run.points["tag"] == "TI-1").sum()
    assert r.journal().empty


# ------------------------------------------------------------------ local: the real engine
def _site_file() -> Path | None:
    p = Path(os.environ.get("PLANTMIND_LIVE_SITE", DEFAULT_SITE))
    return p if p.exists() else None


@pytest.mark.skipif(_site_file() is None, reason="ProcessSimulator live site file not found (PLANTMIND_LIVE_SITE)")
def test_real_engine_backfill_and_resume(conn, tmp_path):
    from plantsim.live import LiveSite

    start = (datetime.now(timezone.utc) - timedelta(days=2)).replace(minute=0, second=0, microsecond=0)
    w = TimescaleWriter(conn)
    LiveSite(_site_file(), tmp_path, writer=w, start=start.isoformat(), log=lambda *_: None
             ).run(until=(start + timedelta(hours=3)).isoformat())
    plants = w.plants
    assert len(plants) >= 2
    n_tags = conn.execute("SELECT count(*) n FROM ts_tags").fetchone()["n"]
    assert n_tags > 100
    end1 = conn.execute("SELECT min(end_ts) e FROM runs").fetchone()["e"]
    assert start + timedelta(hours=2, minutes=50) < end1 <= start + timedelta(hours=3)
    n1 = conn.execute("SELECT count(*) n FROM ts_points").fetchone()["n"]

    # resume: the engine rolls back past its checkpoint and rewrites (primary keys refuse duplicates)
    LiveSite(_site_file(), tmp_path, writer=TimescaleWriter(conn), log=lambda *_: None
             ).run(until=(start + timedelta(hours=4)).isoformat())
    end2 = conn.execute("SELECT min(end_ts) e FROM runs").fetchone()["e"]
    assert end2 > end1 and conn.execute("SELECT count(*) n FROM ts_points").fetchone()["n"] > n1
    r = TimeSeriesReader(conn, as_of=end2)
    latest = r.latest()
    assert len(latest) == n_tags and latest["timestamp"].max() == end2
