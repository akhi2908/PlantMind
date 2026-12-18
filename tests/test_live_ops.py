"""Operations for a live database: retention policies, hourly means, the shared LLM ledger, unattended plant
agents (without calling the model)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pandas as pd
import psycopg
import pytest

from agents import orchestrator, plant
from shared.data.timeseries import TimeSeriesReader
from shared.db import apply_live_policies, connect, ensure_database, migrate, reset
from shared.llm_budget import Budget, BudgetExceeded
from shared.provenance import from_analytic
from shared.schema import Node, NodeType
from simulator_service.live import TimescaleWriter

from .conftest import TEST_URL

COLS = ["tag", "description", "units", "range_lo", "range_hi", "role", "loop", "dcs_node", "instrument_class"]
T0 = (datetime.now(timezone.utc) - timedelta(days=20)).replace(minute=0, second=0, microsecond=0)


def _ms(t):
    return int(t.timestamp() * 1000)


def _pause_policy_jobs(conn, *proc_names: str) -> None:
    """Stop scheduled policy workers so explicit refresh/compress in the test do not race them."""
    conn.execute(
        "SELECT alter_job(job_id, scheduled => false) FROM timescaledb_information.jobs "
        "WHERE proc_name = ANY(%s)",
        (list(proc_names),),
    )


def _compress_old_chunks(conn) -> None:
    """Compress chunks older than 7 days. Ignore races with an in-flight policy compress."""
    chunks = conn.execute(
        "SELECT ch FROM show_chunks('ts_points', older_than => now() - interval '7 days') AS ch"
    ).fetchall()
    for row in chunks:
        try:
            conn.execute("SELECT compress_chunk(%s::regclass, true)", (row["ch"],))
        except psycopg.errors.DuplicateObject:
            pass


@pytest.fixture
def policy_db(db_url):
    """A separate database: policies start background jobs, kept away from the shared test database."""
    url = TEST_URL + "_policies"
    ensure_database(url)
    with connect(url) as c:
        reset(c)
        migrate(c)
        yield c
    base, name = url.rsplit("/", 1)
    with connect(f"{base}/postgres") as admin:
        admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


def test_policies_hourly_and_writes(policy_db):
    c = policy_db
    w = TimescaleWriter(c)
    w.open(pd.DataFrame([("P1:TI-1", "t", "degC", 0.0, 100.0, "IND", "", "", "")], columns=COLS),
           {"name": "test"}, _ms(T0), fresh=True)
    pts = [("P1:TI-1", _ms(T0 + timedelta(minutes=10 * k)), float(k % 6), 0) for k in range(20 * 144)]
    w.write(pts, [], [], pts[-1][1], "backfill")
    apply_live_policies(c)
    apply_live_policies(c)                                     # idempotent
    jobs = {r["proc_name"] for r in c.execute("SELECT proc_name FROM timescaledb_information.jobs").fetchall()}
    assert {"policy_compression", "policy_retention", "policy_refresh_continuous_aggregate"} <= jobs
    _pause_policy_jobs(c, "policy_compression", "policy_refresh_continuous_aggregate")
    c.execute("CALL refresh_continuous_aggregate('ts_hourly', NULL, NULL)")
    _compress_old_chunks(c)
    r = TimeSeriesReader(c, as_of=T0 + timedelta(days=19))
    h = r.hourly("P1:TI-1", start=T0, end=T0 + timedelta(days=1))
    assert len(h) == 24 and h["value"].round(6).eq(2.5).all()
    assert len(r.query("P1:TI-1", start=T0, end=T0 + timedelta(hours=1))) == 7     # compressed chunks read back
    w.rollback(_ms(T0 + timedelta(days=19)))                    # deletes still work
    assert c.execute("SELECT max(ts) m FROM ts_points").fetchone()["m"] == T0 + timedelta(days=19)
    w.open(pd.DataFrame([("P1:TI-1", "t", "degC", 0.0, 100.0, "IND", "", "", "")], columns=COLS),
           {"name": "test"}, _ms(T0), fresh=True)               # a fresh start clears compressed chunks too
    assert c.execute("SELECT count(*) n FROM ts_points").fetchone()["n"] == 0


def test_budget_in_database_is_shared(conn):
    usage = {"input_tokens": 100_000, "output_tokens": 10_000}      # $0.60
    a, b = Budget("plant:test", 1.0, conn=conn), Budget("plant:test", 1.0, conn=conn)
    a.charge("claude-opus-5-5", usage)
    assert b.spent() == pytest.approx(0.6)
    with pytest.raises(BudgetExceeded):
        b.check(0.5)
    assert orchestrator.plant_budget(conn).conn is conn


def test_plant_agents_take_each_case_once(conn, monkeypatch):
    w = TimescaleWriter(conn)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    w.open(pd.DataFrame([("P1:TI-1", "t", "degC", 0.0, 100.0, "IND", "", "", "")], columns=COLS),
           {"name": "test"}, _ms(now - timedelta(days=5)), fresh=True)
    w.write([], [], [], _ms(now), "live")
    from knowledge.graph import PostgresGraph
    g = PostgresGraph(conn)
    for cid, age in (("case:CASE-000001", timedelta(days=4)), ("case:CASE-000002", timedelta(hours=3))):
        g.upsert_node(Node(id=cid, type=NodeType.CASE, event_time=now - age,
                           provenance=from_analytic("matching", 0.7, "test"),
                           props={"title": "Suspected fouling", "status": "open"}))
    calls = []

    def fake_run(ctx, q, **kw):
        calls.append((q, kw["agent"], kw["budget"].job))
        return SimpleNamespace(text="reviewed; proposed nothing", cost_usd=0.12)
    monkeypatch.setattr(orchestrator, "run", fake_run)
    assert plant.triage(conn) == {"done": 1, "skipped": 1, "failed": 0, "waiting": 0}
    assert len(calls) == 1 and "case:CASE-000002" in calls[0][0] and calls[0][1] == "reliability"
    assert calls[0][2].startswith("plant:")
    assert plant.triage(conn) == {"done": 0, "skipped": 0, "failed": 0, "waiting": 0}     # each case once
    g.upsert_node(Node(id="case:CASE-000003", type=NodeType.CASE, event_time=now - timedelta(hours=1),
                       provenance=from_analytic("matching", 0.7, "test"), props={"title": "x", "status": "open"}))
    Budget(orchestrator.plant_budget().job, 3.0, conn=conn).charge("claude-opus-5-5", {"output_tokens": 150_000})
    assert plant.triage(conn)["waiting"] == 1                    # the day's $3 is spent: it waits for tomorrow


def test_first_start_reviews_the_latest_case_whatever_its_age(conn, monkeypatch):
    # after a 6-month backfill every case is old: the newest one is still reviewed once, the rest are skipped
    w = TimescaleWriter(conn)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    w.open(pd.DataFrame([("P1:TI-1", "t", "degC", 0.0, 100.0, "IND", "", "", "")], columns=COLS),
           {"name": "test"}, _ms(now - timedelta(days=30)), fresh=True)
    w.write([], [], [], _ms(now), "live")
    from knowledge.graph import PostgresGraph
    g = PostgresGraph(conn)
    for cid, age in (("case:CASE-000001", timedelta(days=20)), ("case:CASE-000002", timedelta(days=9))):
        g.upsert_node(Node(id=cid, type=NodeType.CASE, event_time=now - age,
                           provenance=from_analytic("matching", 0.7, "test"), props={"title": "x", "status": "open"}))
    calls = []
    monkeypatch.setattr(orchestrator, "run", lambda ctx, q, **kw: calls.append(q) or
                        SimpleNamespace(text="reviewed", cost_usd=0.1))
    assert plant.triage(conn) == {"done": 1, "skipped": 1, "failed": 0, "waiting": 0}
    assert "case:CASE-000002" in calls[0]
    g.upsert_node(Node(id="case:CASE-000003", type=NodeType.CASE, event_time=now - timedelta(days=5),
                       provenance=from_analytic("matching", 0.7, "test"), props={"title": "x", "status": "open"}))
    assert plant.triage(conn)["skipped"] == 1                    # only on first start


def test_live_lag_while_the_simulator_builds_history(conn):
    from shared.data.clock import live_lag
    assert live_lag(conn) is None                                # no live data: batch or empty
    w = TimescaleWriter(conn)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    w.open(pd.DataFrame([("P1:TI-1", "t", "degC", 0.0, 100.0, "IND", "", "", "")], columns=COLS),
           {"name": "test"}, _ms(now - timedelta(days=180)), fresh=True)
    w.write([], [], [], _ms(now - timedelta(days=100)), "backfill")
    assert live_lag(conn) > timedelta(days=99)                   # backfill running: workers wait
    w.write([], [], [], _ms(now - timedelta(minutes=1)), "live")
    assert live_lag(conn) is None
