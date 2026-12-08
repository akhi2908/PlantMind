"""Clock, clock-capped reads, graph visibility. Needs the database."""
from datetime import datetime, timedelta, timezone

import pytest

from knowledge.graph import PostgresGraph
from shared.data import clock
from shared.data.timeseries import TimeSeriesReader
from shared.provenance import from_agent, from_analytic, from_pack
from shared.schema import Edge, EdgeType, Node, NodeType
from simulator_service.writer import load_run

from .conftest import DEMO_START, synthetic_run

pytestmark = pytest.mark.db


@pytest.fixture
def loaded(conn):
    run = synthetic_run(days=2)
    load_run(conn, "TST", run, DEMO_START)
    return conn


def test_load_shifts_to_demo_start(loaded):
    start, end = clock.run_window(loaded)
    assert start == datetime(2026, 1, 5, tzinfo=timezone.utc)
    assert end - start == timedelta(days=2) - timedelta(minutes=1)


def test_clock_controls(loaded):
    sid = clock.create_session(loaded, "u1", speed=0, playing=False, mode="replay")
    start, end = clock.run_window(loaded)
    assert clock.now(loaded, sid) == start
    clock.seek(loaded, sid, start + timedelta(hours=10))
    assert clock.now(loaded, sid) == start + timedelta(hours=10)
    clock.seek(loaded, sid, end + timedelta(days=5))          # capped at the end of the run
    assert clock.now(loaded, sid) == end
    clock.seek(loaded, sid, start + timedelta(hours=1))       # rewinding is allowed
    clock.set_speed(loaded, sid, 3600)
    clock.play(loaded, sid)
    assert clock.now(loaded, sid) > start + timedelta(hours=1)


def test_reads_never_pass_the_clock(loaded):
    sid = clock.create_session(loaded, "u1", playing=False, mode="replay")
    start, _ = clock.run_window(loaded)
    cap = start + timedelta(hours=12)
    clock.seek(loaded, sid, cap)
    r = TimeSeriesReader(loaded, session_id=sid)
    far = start + timedelta(days=10)
    raw = r.query(["TST:TI-1"], end=far)
    assert raw.timestamp.max() <= cap and len(raw) == 12 * 60 + 1
    res = r.query(["TST:TI-1"], end=far, resample="1h")
    assert res.timestamp.max() <= cap
    assert (r.latest().timestamp <= cap).all()
    evs = r.events()
    assert len(evs) == 0                       # first setpoint change is at hour 16
    clock.seek(loaded, sid, start + timedelta(hours=20))
    evs = r.events()
    assert [(e.previous, e.value) for e in evs] == [(50.0, 55.0)]


def test_reader_needs_exactly_one_cap(loaded):
    with pytest.raises(ValueError):
        TimeSeriesReader(loaded)


def _setup_graph(conn):
    g = PostgresGraph(conn)
    p = from_pack("test")
    g.upsert_node(Node(id="plant:TST", type=NodeType.PLANT, provenance=p, props={"name": "Test", "code": "TST"}))
    g.upsert_node(Node(id="unit:TST:u1", type=NodeType.UNIT, provenance=p, props={"name": "U1"}))
    g.upsert_node(Node(id="eq:TST:E-1", type=NodeType.EQUIPMENT, provenance=p,
                       props={"name": "E1", "equipment_class": "vessel"}))
    g.add_edge(Edge(src="plant:TST", dst="unit:TST:u1", type=EdgeType.CONTAINS, provenance=p))
    g.add_edge(Edge(src="unit:TST:u1", dst="eq:TST:E-1", type=EdgeType.CONTAINS, provenance=p))
    return g


def test_graph_visibility_by_clock_and_session(loaded):
    g = _setup_graph(loaded)
    start, _ = clock.run_window(loaded)
    a = from_analytic("t", 0.7)
    aid = g.next_record_id(NodeType.ALERT)
    g.upsert_node(Node(id=aid, type=NodeType.ALERT, provenance=a, event_time=start + timedelta(hours=5),
                       props={"severity": "medium", "detector": "t", "message": "m",
                              "cleared_at": (start + timedelta(hours=9)).isoformat()}))
    g.add_edge(Edge(src=aid, dst="eq:TST:E-1", type=EdgeType.RAISED_FOR, provenance=a))
    s1 = clock.create_session(loaded, "u1", playing=False, mode="replay")
    s2 = clock.create_session(loaded, "u2", playing=False, mode="replay")
    cid = g.next_record_id(NodeType.CASE)
    g.upsert_node(Node(id=cid, type=NodeType.CASE, provenance=from_agent("x", 0.6), session_id=s1,
                       event_time=start + timedelta(hours=1), props={"title": "agent case"}))

    v1, v2 = g.view(session_id=s1), g.view(session_id=s2)
    clock.seek(loaded, s1, start + timedelta(hours=2))
    assert v1.get_node(aid) is None                     # alert is in the future
    assert v1.get_node(cid) is not None                  # own case visible
    assert v2.get_node(cid) is None                      # other session's case is not
    clock.seek(loaded, s1, start + timedelta(hours=6))
    assert v1.get_node(aid).props["cleared_at"] is None  # clears later: hidden for now
    clock.seek(loaded, s1, start + timedelta(hours=10))
    assert v1.get_node(aid).props["cleared_at"] is not None
    sub = v1.get_subgraph("eq:TST:E-1", depth=1)
    assert {n.id for n in sub.nodes} == {"eq:TST:E-1", "unit:TST:u1", aid}
    assert {n.id for n in v1.find_nodes(NodeType.EQUIPMENT, plant="TST")} == {"eq:TST:E-1"}
    assert clock.next_event_time(loaded, s2) == start + timedelta(hours=5)


def test_record_ids_are_sequential(conn):
    g = PostgresGraph(conn)
    assert g.next_record_id(NodeType.ALERT) == "alert:ALR-000001"
    assert g.next_record_id(NodeType.ALERT) == "alert:ALR-000002"


# ---------- contracts-v2: live and replay clocks, shared agent records ----------

def test_live_clock_follows_latest_data(loaded):
    start, end = clock.run_window(loaded)                       # the demo run lies in the past
    sid = clock.create_session(loaded, "u1")                    # live by default
    st = clock.state(loaded, sid)
    assert st["mode"] == "live" and st["now"] == end and st["behind_live_s"] == 0
    # new data moves the cap: a live clock follows it, never past the wall clock
    loaded.execute("UPDATE runs SET end_ts = now() + interval '10 days'")
    t = clock.now(loaded, sid)
    assert abs((t - datetime.now(timezone.utc)).total_seconds()) < 60


def test_replay_and_back_to_live(loaded):
    start, end = clock.run_window(loaded)
    sid = clock.create_session(loaded, "u1", playing=False)     # live; replay starts paused
    clock.seek(loaded, sid, start + timedelta(hours=3))         # rewinding switches to replay
    st = clock.state(loaded, sid)
    assert st["mode"] == "replay" and st["now"] == start + timedelta(hours=3)
    assert st["behind_live_s"] == pytest.approx((end - start - timedelta(hours=3)).total_seconds())
    clock.seek(loaded, sid, end + timedelta(days=3))            # never past the data's latest time
    assert clock.now(loaded, sid) == end
    clock.go_live(loaded, sid)
    assert clock.state(loaded, sid)["mode"] == "live" and clock.now(loaded, sid) == end
    clock.pause(loaded, sid)                                    # any control enters replay at the current time
    assert clock.state(loaded, sid)["mode"] == "replay" and clock.now(loaded, sid) == end


def test_agent_records_are_shared(loaded):
    g = PostgresGraph(loaded)
    start, _ = clock.run_window(loaded)
    s1 = clock.create_session(loaded, "u1", playing=False, mode="replay")
    s2 = clock.create_session(loaded, "u2", playing=False, mode="replay")
    shared = g.next_record_id(NodeType.CASE)
    g.upsert_node(Node(id=shared, type=NodeType.CASE, provenance=from_agent("reliability", 0.7),
                       event_time=start + timedelta(hours=1), props={"title": "shared"}))
    private = g.next_record_id(NodeType.PROPOSAL)
    g.upsert_node(Node(id=private, type=NodeType.PROPOSAL, provenance=from_agent("chat", 0.7), session_id=s1,
                       event_time=start + timedelta(hours=1),
                       props={"kind": "work_order", "title": "t", "reason": "r", "requested_by": "user:u1"}))
    for s in (s1, s2):
        clock.seek(loaded, s, start + timedelta(hours=2))
    v1, v2 = g.view(session_id=s1), g.view(session_id=s2)
    assert v1.get_node(shared) and v2.get_node(shared)          # every visitor sees the agents' plant records
    assert v1.get_node(private) and v2.get_node(private) is None
    clock.seek(loaded, s2, start)                               # replaying before it: not there yet
    assert v2.get_node(shared) is None


def test_chat_history_is_per_session(loaded):
    sid = clock.create_session(loaded, "u1")
    loaded.execute("INSERT INTO chat_messages (session_id, plant_time, role, content) VALUES (%s, %s, 'user', %s)",
                   (sid, clock.now(loaded, sid), '{"text": "hi"}'))
    loaded.execute("DELETE FROM plant_clock WHERE session_id = %s", (sid,))
    assert loaded.execute("SELECT count(*) AS n FROM chat_messages").fetchone()["n"] == 0


def test_work_order_results_hidden_until_closed(loaded):
    """A work order updated in place on closure must not show its finding, cost or found failure mode to anyone
    replaying a time before the closure."""
    from shared.provenance import from_human
    g = PostgresGraph(loaded)
    start, _ = clock.run_window(loaded)
    a = from_pack("p")
    g.upsert_node(Node(id="eq:TST:E-1", type=NodeType.EQUIPMENT, provenance=a,
                       props={"name": "e", "equipment_class": "heat_exchanger"}))
    g.upsert_node(Node(id="fm:TST:fouling", type=NodeType.FAILURE_MODE, provenance=a,
                       props={"name": "fouling", "description": "d"}))
    wo = g.next_record_id(NodeType.WORK_ORDER)
    closed = start + timedelta(hours=10)
    g.upsert_node(Node(id=wo, type=NodeType.WORK_ORDER, provenance=from_human("u1"),
                       event_time=start + timedelta(hours=2),
                       props={"title": "clean", "status": "closed", "finding": "bundle fouled", "cost": 1200.0,
                              "closed_at": closed.isoformat()}))
    g.add_edge(Edge(src=wo, dst="fm:TST:fouling", type=EdgeType.FOUND, provenance=from_human("u1")))
    sid = clock.create_session(loaded, "u1", playing=False, mode="replay")
    v = g.view(session_id=sid)

    clock.seek(loaded, sid, start + timedelta(hours=5))          # open, job not done
    n = v.get_node(wo)
    assert n.props["finding"] is None and n.props["cost"] is None and n.props["status"] == "in_progress"
    assert not v.neighbors(wo, [EdgeType.FOUND], "out")
    assert not v.neighbors("fm:TST:fouling", [EdgeType.FOUND], "in")
    assert all(x.props["finding"] is None for x in v.find_nodes(NodeType.WORK_ORDER))

    clock.seek(loaded, sid, closed)                              # closed: results visible
    n = v.get_node(wo)
    assert n.props["finding"] == "bundle fouled" and n.props["cost"] == 1200.0
    assert [x.id for _, x in v.neighbors(wo, [EdgeType.FOUND], "out")] == ["fm:TST:fouling"]
