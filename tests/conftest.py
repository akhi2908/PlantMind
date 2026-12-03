"""Test fixtures. DB tests use a separate database (plantmind_test), reset once per test session.

Start the database first: docker compose up -d db
"""
from __future__ import annotations

import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg
import pytest

from shared.db import connect, migrate, reset
from shared.schema.nodes import TagRole
from shared.schema.timeseries import TagSpec
from simulator_service.adapters.base import RunData

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "packs" / "ammonia_urea"
DEFAULT_AMM_RUN = ROOT.parent / "ProcessSimulator" / "AmmoniaSim" / "runs" / "demo"
ADMIN_URL = os.environ.get("PLANTMIND_DATABASE_URL", "postgresql://plantmind:plantmind@localhost:5433/plantmind")
TEST_URL = ADMIN_URL.rsplit("/", 1)[0] + "/plantmind_test"


def amm_run_dir() -> Path | None:
    p = Path(os.environ.get("PLANTMIND_AMM_RUN", DEFAULT_AMM_RUN))
    return p if (p / "historian.parquet").exists() else None


@pytest.fixture(scope="session")
def amm_run() -> Path:
    p = amm_run_dir()
    if p is None:
        pytest.skip("AmmoniaSim demo run not found (set PLANTMIND_AMM_RUN)")
    os.environ.setdefault("PLANTMIND_AMM_RUN", str(p))
    return p


@pytest.fixture(scope="session")
def db_url() -> str:
    try:
        with psycopg.connect(ADMIN_URL, autocommit=True) as c:
            if not c.execute("SELECT 1 FROM pg_database WHERE datname = 'plantmind_test'").fetchone():
                c.execute("CREATE DATABASE plantmind_test")
    except psycopg.OperationalError:
        pytest.skip("database not running (docker compose up -d db)")
    with connect(TEST_URL) as c:
        reset(c)
        migrate(c)
    return TEST_URL


@pytest.fixture
def conn(db_url):
    """A connection to a clean test database (data tables truncated, schema kept)."""
    with connect(db_url) as c:
        c.execute("TRUNCATE ts_points, ts_tags, runs, plant_clock, edges, nodes, chunks RESTART IDENTITY CASCADE")
        for s in ("seq_alert", "seq_case", "seq_work_order", "seq_proposal"):
            c.execute(f"ALTER SEQUENCE {s} RESTART WITH 1")
        yield c


def synthetic_run(days: float = 2, step_s: int = 60, start=datetime(2025, 6, 1, tzinfo=timezone.utc)) -> RunData:
    """Two tags: a ramp indicator and a setpoint with two changes."""
    n = int(days * 86400 / step_s)
    t = pd.date_range(start, periods=n, freq=f"{step_s}s", tz="UTC")
    ramp = pd.DataFrame({"tag": "TI-1", "timestamp": t, "value": np.linspace(0, 100, n), "quality": 0})
    sp_vals = np.where(np.arange(n) < n // 3, 50.0, np.where(np.arange(n) < 2 * n // 3, 55.0, 52.0))
    sp = pd.DataFrame({"tag": "XIC-1.SP", "timestamp": t, "value": sp_vals, "quality": 0})
    pts = pd.concat([ramp, sp], ignore_index=True)
    pts["quality"] = pts["quality"].astype("int16")
    tags = [TagSpec(tag="TI-1", description="test temperature", units="degC", range_lo=0, range_hi=100,
                    role=TagRole.IND),
            TagSpec(tag="XIC-1.SP", description="test setpoint", units="-", range_lo=0, range_hi=100,
                    role=TagRole.SP, loop="XIC-1")]
    return RunData("synthetic", tags, pts, t[0].to_pydatetime(), t[-1].to_pydatetime())


DEMO_START = date(2026, 1, 5)
