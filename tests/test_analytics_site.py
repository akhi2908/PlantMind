"""Whole site, end to end on the real pack and both demo runs: one-shift site load, every detector, operator-action
labels, cross-plant attribution."""
import os
from datetime import timedelta
from pathlib import Path

import pytest

from shared.db import connect
from shared.packs import load_pack
from shared.schema import EdgeType, NodeType, parse_id
from simulator_service.writer import load_site

from .conftest import DEMO_START, PACK, ROOT, amm_run_dir, synthetic_run

DEFAULT_UREA_RUN = ROOT.parent / "ProcessSimulator" / "UreaSim" / "runs" / "demo"

pytestmark = pytest.mark.db


def test_site_load_uses_one_shift(conn):
    a = synthetic_run(days=1)
    b = synthetic_run(days=1, start=a.start + timedelta(days=1, hours=5))     # starts a day later
    shift = load_site(conn, {"AAA": a, "BBB": b}, DEMO_START)
    rows = {r["plant"]: r for r in conn.execute("SELECT * FROM runs").fetchall()}
    assert rows["AAA"]["shift"] == rows["BBB"]["shift"] == shift
    assert rows["AAA"]["start_ts"].date() == DEMO_START
    assert rows["BBB"]["start_ts"] - rows["AAA"]["start_ts"] == timedelta(days=1, hours=5)   # alignment kept


@pytest.fixture(scope="module")
def site(db_url):
    urea = Path(os.environ.get("PLANTMIND_UREA_RUN", DEFAULT_UREA_RUN))
    amm = amm_run_dir()
    if amm is None or not (urea / "historian.parquet").exists():
        pytest.skip("AmmoniaSim and UreaSim demo runs needed (PLANTMIND_AMM_RUN, PLANTMIND_UREA_RUN)")
    os.environ.setdefault("PLANTMIND_AMM_RUN", str(amm))
    os.environ.setdefault("PLANTMIND_UREA_RUN", str(urea))
    from simulator_service.site import build_site
    with connect(db_url) as c:
        c.execute("TRUNCATE ts_points, ts_snapshot, ts_journal, plant_commands, analytics_baselines, llm_spend, plant_agent_runs, ts_tags, runs, plant_clock, edges, nodes, chunks RESTART IDENTITY CASCADE")
        out = build_site(c, load_pack(PACK), DEMO_START)
        yield c, out


def _alerts(c):
    from knowledge.graph import PostgresGraph
    from shared.data.clock import run_window
    start, end = run_window(c)
    view = PostgresGraph(c).view(as_of=end)
    rows = []
    for a in view.find_nodes(NodeType.ALERT, limit=10000):
        eqs = [n.id for _, n in view.neighbors(a.id, [EdgeType.RAISED_FOR], "out")]
        rows.append({"node": a, "day": (a.event_time - start).total_seconds() / 86400,
                     "plant": parse_id(eqs[0])[1],
                     "why": [(n.id, e.props) for e, n in view.neighbors(a.id, [EdgeType.EXPLAINED_BY], "out")]})
    return view, start, rows


def test_site_loads_both_plants(site):
    c, out = site
    assert set(out["analytics"]) == {"AMM", "UREA"}
    shifts = {r["shift"] for r in c.execute("SELECT shift FROM runs").fetchall()}
    assert len(shifts) == 1
    for counts in out["analytics"].values():
        assert counts["alerts_data_quality"] >= 1 and counts["alerts_control_loop"] >= 1


def test_fouling_case_opens_on_time(site):
    c, _ = site
    view, start, _ = _alerts(c)
    # The ammonia cooler-fouling case: the one that suspects that failure mode (other plants have fouling too).
    case = next(n for n in view.find_nodes(NodeType.CASE)
                if any(nb.id == "fm:AMM:cooler-fouling" for _, nb in view.neighbors(n.id, [EdgeType.SUSPECTS], "out")))
    day = (case.event_time - start).total_seconds() / 86400
    assert 26.0 <= day <= 26.6, day
    rl = case.props["remaining_life"]
    assert rl and rl["rate_per_day"] > 0 and rl["hours_left"] is not None


def test_makeup_cut_is_an_expected_response(site):
    """Every ammonia process or saturation alert in the makeup-cut window is labelled, none opens a case."""
    c, _ = site
    view, _, rows = _alerts(c)
    cut = [r for r in rows if r["plant"] == "AMM" and 14.5 <= r["day"] <= 15.3
           and r["node"].props["category"] != "data_quality"]
    assert len(cut) >= 8
    assert all(r["node"].props["explanation"] == "expected_response" for r in cut)
    assert all(not view.neighbors(r["node"].id, [EdgeType.OPENED], "out") for r in cut)
    assert {i for r in cut for i, _ in r["why"]} == {"tag:AMM:FIC-101.SP"}


def test_makeup_cut_is_attributed_upstream_in_urea(site):
    c, _ = site
    view, _, rows = _alerts(c)
    urea = [r for r in rows if r["plant"] == "UREA" and 14.5 <= r["day"] <= 14.8]
    attributed = [r for r in urea if r["node"].props["explanation"] == "upstream_plant"]
    assert attributed, "no urea alert attributed to the ammonia plant"
    for r in attributed:
        targets = {i for i, _ in r["why"]}
        assert "tag:AMM:FIC-101.SP" in targets
        assert any(parse_id(i)[0] is NodeType.ALERT for i in targets)
        assert not view.neighbors(r["node"].id, [EdgeType.OPENED], "out")
    co2 = [r for r in attributed if "CO2 compressor" in r["node"].props["message"]]
    assert co2, "the CO2 cut on the urea compressor is not attributed"


def test_alerts_are_never_explained_by_later_events(site):
    c, _ = site
    _, _, rows = _alerts(c)
    for r in rows:
        for _, props in r["why"]:
            assert props["lag_minutes"] >= 0


def test_pack_settings_keep_todays_counts(site):
    """Settings now come from the pack (today's values) and the in-force rule expires after 24 h: same alerts and
    cases as before on the demo runs."""
    _, out = site
    got = {p: (c["alerts"], c.get("cases", 0)) for p, c in out["analytics"].items()}
    assert got == {"AMM": (33, 2), "UREA": (38, 5)}, got
