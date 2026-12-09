"""Approved changes reach a live plant: approval writes a plant command, the engine's inbox hands it over and marks
it, and the proposal shows the result (masked in replay before the plant handled it). A local test runs
ProcessSimulator's real engine with the inbox."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from agents import approvals, read
from agents.tools.core import ToolContext
from knowledge.graph import PostgresGraph
from shared.data import clock
from shared.provenance import from_agent, from_pack
from shared.schema import Node, NodeType
from shared.schema.nodes import ProposalKind
from simulator_service.live import CommandInbox, TimescaleWriter

from .test_live_writer import _site_file

T0 = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=2)
COLS = ["tag", "description", "units", "range_lo", "range_hi", "role", "loop", "dcs_node", "instrument_class"]


def _ms(t):
    return int(t.timestamp() * 1000)


def _live_site(conn):
    """A live database with one loop: the writer's tags, history to now, and the tag nodes the registry would add."""
    w = TimescaleWriter(conn)
    tags = pd.DataFrame([("P1:XIC-1.SP", "test setpoint", "-", 0.0, 100.0, "SP", "P1:XIC-1", "", ""),
                         ("P1:XIC-1.MODE", "test mode", "-", 0.0, 1.0, "MODE", "P1:XIC-1", "", ""),
                         ("P1:XIC-2.SP", "controller-written", "-", 0.0, 100.0, "SP", "P1:XIC-2", "", "")],
                        columns=COLS)
    w.open(tags, {"name": "test"}, _ms(T0), fresh=True)
    w.write([("P1:XIC-1.SP", _ms(T0), 50.0, 0)], [("P1:XIC-1.SP", _ms(T0 + timedelta(minutes=110)), 50.0, 0)], [],
            _ms(T0 + timedelta(minutes=110)), "live")
    g = PostgresGraph(conn)
    for key, role in (("XIC-1.SP", "SP"), ("XIC-1.MODE", "MODE"), ("XIC-2.SP", "SP")):
        g.upsert_node(Node(id=f"tag:P1:{key}", type=NodeType.TAG, provenance=from_pack("test"),
                           props={"description": key, "units": "-", "range_lo": 0, "range_hi": 100 if role == "SP" else 1,
                                  "role": role, "series_key": f"P1:{key}",
                                  "attributes": {"settable": False} if key == "XIC-2.SP" else {}}))
    return w


def _propose(conn, sid, tag, value):
    return approvals.create(conn, sid, kind=ProposalKind.SETPOINT_CHANGE, title=f"Change {tag} to {value:g}",
                            reason="test proposal", payload={"tag_id": tag, "value": value},
                            provenance=from_agent("test", 0.7), requested_by="agent:test")


def test_rules_for_live_targets(conn):
    _live_site(conn)
    sid = clock.create_session(conn, "u1")
    with pytest.raises(approvals.ApprovalError, match="written by a controller"):
        _propose(conn, sid, "tag:P1:XIC-2.SP", 40)
    with pytest.raises(approvals.ApprovalError, match="mode is 0"):
        _propose(conn, sid, "tag:P1:XIC-1.MODE", 0.5)
    assert _propose(conn, sid, "tag:P1:XIC-1.MODE", 0).props["status"] == "pending"


def test_approved_change_goes_to_the_plant(conn):
    w = _live_site(conn)
    sid = clock.create_session(conn, "u1")                       # live: the clock is the latest scan
    applied = _propose(conn, sid, "tag:P1:XIC-1.SP", 55)
    refused = _propose(conn, sid, "tag:P1:XIC-1.SP", 60)
    rejected = _propose(conn, sid, "tag:P1:XIC-1.SP", 65)
    approvals.decide(conn, sid, applied.id, approve=True, user_id="a1")
    approvals.decide(conn, sid, refused.id, approve=True, user_id="a1")
    approvals.decide(conn, sid, rejected.id, approve=False, user_id="a1")
    inbox = CommandInbox(conn)
    pending = inbox.pending()
    assert [(p[1], p[2], p[3]) for p in pending] == [("P1:XIC-1.SP", 55.0, "user:a1"), ("P1:XIC-1.SP", 60.0, "user:a1")]
    assert pending[0][4].startswith(applied.id)

    # the engine's next scan handles both
    t1 = T0 + timedelta(minutes=111)
    inbox.mark(pending[0][0], "applied", _ms(t1))
    inbox.mark(pending[1][0], "rejected", _ms(t1), "cannot set P1:XIC-1.SP in cascade")
    assert inbox.pending() == []
    assert [h[0] for h in inbox.handled_after(_ms(t1) - 1)] == [pending[0][0], pending[1][0]]
    assert inbox.handled_after(_ms(t1)) == []
    w.write([], [], [(_ms(t1), "P1:XIC-1.SP", 50.0, 55.0, "user:a1", applied.id)], _ms(t1), "live")

    ctx = ToolContext(conn, sid)
    by_id = {p["id"]: p for p in read.proposals(ctx)["proposals"]}
    assert by_id[applied.id]["status"] == "applied" and by_id[applied.id]["applied_at"] == t1.isoformat()
    assert by_id[refused.id]["status"] == "approved"
    assert "cannot set" in by_id[refused.id]["attributes"]["log"]
    assert by_id[rejected.id]["status"] == "rejected"
    j = ctx.reader.journal()
    assert list(j["user"]) == ["user:a1"]

    # a replay before the plant handled them shows them approved, with no plant result
    rid = clock.create_session(conn, "u2", mode="replay", playing=False)
    clock.seek(conn, rid, T0 + timedelta(minutes=110, seconds=30))
    past = {p["id"]: p for p in read.proposals(ToolContext(conn, rid))["proposals"]}
    assert past[applied.id]["status"] == "approved" and past[applied.id]["applied_at"] is None
    assert "plant" not in past[refused.id]["attributes"]


@pytest.mark.skipif(_site_file() is None, reason="ProcessSimulator live site file not found (PLANTMIND_LIVE_SITE)")
def test_real_engine_applies_commands(conn, tmp_path):
    """The engine handles commands only in real time: 10 minutes of history, then about 30 s live."""
    import time

    from plantsim.live import LiveSite

    from shared.data.timeseries import TimeSeriesReader

    w = TimescaleWriter(conn)
    LiveSite(_site_file(), tmp_path, writer=w, inbox=CommandInbox(conn), backfill_days=10 / 1440,
             log=lambda *_: None).run(until="now")
    sp = conn.execute("SELECT series_key FROM ts_tags WHERE role = 'SP' ORDER BY series_key").fetchone()["series_key"]
    now = conn.execute("SELECT min(end_ts) e FROM runs").fetchone()["e"]
    cur = float(TimeSeriesReader(conn, as_of=now).latest([sp])["value"].iloc[0])
    conn.execute("INSERT INTO plant_commands (proposal_id, series_key, value, user_name) VALUES "
                 "('prop:T-1', %s, %s, 'user:a1'), ('prop:T-2', 'P9:NOPE.SP', 1, 'user:a1')", (sp, cur))
    deadline = time.time() + 30
    LiveSite(_site_file(), tmp_path, writer=TimescaleWriter(conn), inbox=CommandInbox(conn), log=lambda *_: None
             ).run(stop=lambda: time.time() > deadline or conn.execute(
                 "SELECT count(*) n FROM plant_commands WHERE status = 'pending'").fetchone()["n"] == 0)
    rows = {r["proposal_id"]: r for r in conn.execute("SELECT * FROM plant_commands").fetchall()}
    assert rows["prop:T-2"]["status"] == "rejected" and "prefix" in rows["prop:T-2"]["reason"]
    assert rows["prop:T-1"]["status"] in ("applied", "rejected") and rows["prop:T-1"]["handled_at"] is not None
    if rows["prop:T-1"]["status"] == "applied":
        j = conn.execute("SELECT * FROM ts_journal WHERE user_name = 'user:a1'").fetchall()
        assert [e["series_key"] for e in j] in ([], [sp])      # journalled once its scan is flushed
