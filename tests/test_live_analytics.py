"""Live analytics: segments per baseline version, records updated in place across runs (same ids), small steps
ignored, alerts carried across a baseline refresh. Synthetic live data in CI; a local test uses the real engine."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest

from analytics.live import LiveConfig, run_live, versions
from knowledge.graph import PostgresGraph
from shared.provenance import from_pack
from shared.schema import Edge, EdgeType, Node, NodeType
from shared.schema.ids import make_id, tag_id
from simulator_service.live import TimescaleWriter

from .test_live_writer import _site_file

DAY = timedelta(days=1)
T0 = (datetime.now(timezone.utc) - 12 * DAY).replace(minute=0, second=0, microsecond=0)
COLS = ["tag", "description", "units", "range_lo", "range_hi", "role", "loop", "dcs_node", "instrument_class"]
CFG = LiveConfig(first_baseline=7 * DAY, refresh=30 * DAY, learn=30 * DAY, min_deviation_frac=0.015)


def _ms(t):
    return int(t.timestamp() * 1000)


def _signal(n, steps, seed):
    """50 +- 0.2 noise every 10 min, plus (from_day, to_day, size) steps."""
    rng = np.random.default_rng(seed)
    v = 50 + rng.normal(0, 0.2, n)
    days = np.arange(n) / 144
    for a, b, size in steps:
        v[(days >= a) & (days < b)] += size
    return v


def _setup(conn, steps1, steps2):
    w = TimescaleWriter(conn)
    w.open(pd.DataFrame([("P1:TI-1", "t1", "degC", 0.0, 100.0, "IND", "", "", "rtd"),
                         ("P1:TI-2", "t2", "degC", 0.0, 100.0, "IND", "", "", "rtd")], columns=COLS),
           {"name": "test"}, _ms(T0), fresh=True)
    g = PostgresGraph(conn)
    prov = from_pack("test")
    g.upsert_node(Node(id=make_id(NodeType.PLANT, "P1"), type=NodeType.PLANT, provenance=prov,
                       props={"name": "plant", "code": "P1"}))
    for eq, tag in (("E-1", "TI-1"), ("E-2", "TI-2")):
        eid = make_id(NodeType.EQUIPMENT, eq, "P1")
        g.upsert_node(Node(id=eid, type=NodeType.EQUIPMENT, provenance=prov, props={"name": eq, "equipment_class": "vessel"}))
        g.upsert_node(Node(id=tag_id("P1", tag), type=NodeType.TAG, provenance=prov,
                           props={"description": tag, "units": "degC", "range_lo": 0, "range_hi": 100,
                                  "role": "IND", "series_key": f"P1:{tag}"}))
        g.add_edge(Edge(src=eid, dst=tag_id("P1", tag), type=EdgeType.HAS_TAG, provenance=prov))
    n = 12 * 144
    sig = {"P1:TI-1": _signal(n, steps1, 1), "P1:TI-2": _signal(n, steps2, 2)}
    return w, g, sig


def _write_until(w, sig, k0, k1):
    pts = [(key, _ms(T0 + timedelta(minutes=10 * k)), float(v[k]), 0) for key, v in sig.items() for k in range(k0, k1)]
    pts.sort(key=lambda r: (r[1], r[0]))
    w.write(pts, [], [], _ms(T0 + timedelta(minutes=10 * (k1 - 1))), "live")


def _alerts(g, conn):
    end = conn.execute("SELECT min(end_ts) e FROM runs").fetchone()["e"]
    view = g.view(as_of=end)
    out = {}
    for a in view.find_nodes(NodeType.ALERT, limit=1000):
        eq = [n.id for _, n in view.neighbors(a.id, [EdgeType.RAISED_FOR], "out")]
        out[a.id] = (eq, a.event_time, a.props.get("cleared_at"))
    return out


def test_incremental_runs_update_records_in_place(conn):
    # TI-1: a 10 % of span step from day 9 to 10.5 (an alert); TI-2: a 1 % step from day 9.5 (recalibration size)
    w, g, sig = _setup(conn, [(9, 10.5, 10.0)], [(9.5, 99, 1.0)])
    assert run_live(conn, g, cfg=CFG) == {"waiting": f"baseline needs {7 * DAY} of data, have {timedelta(0)}"}
    _write_until(w, sig, 0, int(9.2 * 144))
    out = run_live(conn, g, cfg=CFG)
    v = versions(conn)
    assert [x["version"] for x in v] == [1] and v[0]["valid_from"] == T0 + 7 * DAY
    first = _alerts(g, conn)
    assert len(first) == 1, out
    aid, (eq, start, cleared) = next(iter(first.items()))
    assert eq == [make_id(NodeType.EQUIPMENT, "E-1", "P1")] and cleared is None
    assert T0 + 9 * DAY < start < T0 + 9 * DAY + timedelta(hours=2)

    assert _alerts(g, conn) == first and run_live(conn, g, cfg=CFG) and _alerts(g, conn) == first  # idempotent
    _write_until(w, sig, int(9.2 * 144), 12 * 144)
    run_live(conn, g, cfg=CFG)
    after = _alerts(g, conn)
    assert list(after) == [aid]                                 # same id; the 1 % step on TI-2 raised nothing
    cleared = after[aid][2]
    assert cleared is not None and T0 + 10.5 * DAY < datetime.fromisoformat(cleared) < T0 + 11 * DAY


def test_refresh_carries_an_active_alert(conn):
    w, g, sig = _setup(conn, [(8.5, 10.5, 10.0)], [])
    _write_until(w, sig, 0, 12 * 144)
    cfg = LiveConfig(first_baseline=7 * DAY, refresh=2 * DAY, learn=2 * DAY)
    run_live(conn, g, cfg=cfg)
    v = versions(conn)
    assert [x["valid_from"] for x in v] == [T0 + 7 * DAY, T0 + 9 * DAY, T0 + 11 * DAY]
    ex = v[1]["exclude"]["P1"]
    assert ex and datetime.fromisoformat(ex[0][0]) < T0 + 8.5 * DAY      # the alert's time is not learned from
    alerts = _alerts(g, conn)
    assert len(alerts) == 1, alerts                                   # carried over the refresh at day 9
    (eq, start, cleared), = alerts.values()
    assert start < T0 + 9 * DAY and datetime.fromisoformat(cleared) > T0 + 10.5 * DAY
    run_live(conn, g, cfg=cfg)
    assert _alerts(g, conn) == alerts


@pytest.mark.skipif(_site_file() is None, reason="ProcessSimulator live site file not found (PLANTMIND_LIVE_SITE)")
def test_real_engine_live_analytics(conn, tmp_path):
    """Ten days of real live history, the pack in the graph, live analytics twice: the same records."""
    from plantsim.live import LiveSite

    from shared.packs import load_pack
    from simulator_service.site import build_live_site

    from .conftest import PACK

    start = (datetime.now(timezone.utc) - 10 * DAY).replace(minute=0, second=0, microsecond=0)
    LiveSite(_site_file(), tmp_path, writer=TimescaleWriter(conn), start=start.isoformat(), log=lambda *_: None
             ).run(until=(start + 9 * DAY).isoformat())
    pack = load_pack(PACK)
    build_live_site(conn, pack, documents=False)
    g = PostgresGraph(conn)
    run_live(conn, g, pack)
    v = versions(conn)
    assert len(v) == 1 and v[0]["valid_from"] == start + 7 * DAY
    first = _alerts(g, conn)
    assert all(s >= v[0]["valid_from"] for _, s, _ in first.values())
    LiveSite(_site_file(), tmp_path, writer=TimescaleWriter(conn), log=lambda *_: None
             ).run(until=(start + 10 * DAY).isoformat())
    run_live(conn, g, pack)
    second = _alerts(g, conn)
    assert set(first) <= set(second)
    assert all(second[a][1] == first[a][1] for a in first)            # same alerts, same start times
