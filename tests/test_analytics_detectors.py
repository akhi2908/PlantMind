"""Detectors, explanation and remaining life on synthetic data (no database). Every detector must be causal."""
from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from analytics import explain, rul
from analytics.data import PlantData
from analytics.detectors import baseline, control_loop, data_quality
from shared.schema.timeseries import OperatorEvent

T0 = pd.Timestamp("2026-01-05", tz="UTC")
DAYS = 10
TAGS = [  # series_key, role, loop, instrument_class, lo, hi, dcs_node
    ("P:TI-1", "IND", None, "temperature", 0, 100, "N1"),       # slow drift from day 6
    ("P:TI-2", "IND", None, "temperature", 0, 100, "N1"),       # spikes; stuck day 7.0-7.5
    ("P:LI-3", "IND", None, "level", 0, 100, "N2"),             # inventory ramp (integrating)
    ("P:XC-1.PV", "PV", "XC-1", "flow", 0, 100, "N2"),          # loop: oscillates day 8-9
    ("P:XC-1.SP", "SP", "XC-1", "status", 0, 100, "N2"),        # setpoint step on day 5
    ("P:XC-1.OP", "OP", "XC-1", "valve", 0, 100, "N2"),         # saturates day 4-4.5
    ("P:XC-1.MODE", "MODE", "XC-1", "status", 0, 1, "N2"),
    ("P:XV-1.POS", "IND", None, "valve", 0, 100, "N2"),         # stops following OP day 6.5-7
]
OWNER = {"P:TI-1": "eq:P:E-1", "P:TI-2": "eq:P:E-1", "P:LI-3": "eq:P:T-1", "P:XC-1.PV": "eq:P:XV-1",
         "P:XC-1.SP": "eq:P:XV-1", "P:XC-1.OP": "eq:P:XV-1", "P:XC-1.MODE": "eq:P:XV-1", "P:XV-1.POS": "eq:P:XV-1"}


def _series(seed=1):
    rng = np.random.default_rng(seed)
    t = pd.date_range(T0, periods=DAYS * 1440, freq="1min")
    d = np.asarray((t - T0).total_seconds() / 86400)
    n = len(t)
    ti1 = 50 + rng.normal(0, 0.3, n) + np.where(d > 6, (d - 6) * 5, 0)
    ti2 = 30 + rng.normal(0, 0.3, n)
    li3 = 20 + d * 3 + rng.normal(0, 0.05, n)
    sp = np.where(d < 5, 50.0, 55.0)
    pv = sp + rng.normal(0, 0.3, n) + np.where((d > 8) & (d < 9), 3 * np.sin(2 * np.pi * d * 24 / 0.5), 0)
    op = 40 + rng.normal(0, 0.5, n) + np.where(d >= 5, 5, 0)
    op = np.where((d > 4) & (d < 4.5), 100.0, op)
    pos = op + rng.normal(0, 0.1, n)
    pos = np.where((d > 6.5) & (d < 7), 38.0, pos)
    out = {"P:TI-1": ti1, "P:TI-2": ti2, "P:LI-3": li3, "P:XC-1.PV": pv, "P:XC-1.SP": sp, "P:XC-1.OP": op,
           "P:XC-1.MODE": np.ones(n), "P:XV-1.POS": pos}
    q = {k: np.zeros(n, dtype=int) for k in out}
    for day in (3.5, 6.2, 6.9):                                 # spikes on TI-2 (two within 3 days after baseline)
        i = int(day * 1440)
        out["P:TI-2"][i] += 40
    stuck = (d >= 7.0) & (d < 7.5)
    keep = {k: np.ones(n, dtype=bool) for k in out}
    keep["P:TI-2"] &= ~stuck                                    # compressed: a frozen reading stores nothing
    i = int(5.5 * 1440)                                         # outage on node N2: one bad point, 30 min gap
    for k in ("P:LI-3", "P:XC-1.PV"):
        q[k][i] = 2
        keep[k][i + 1:i + 30] = False
    raw = {}
    for k, v in out.items():
        raw[k] = pd.DataFrame({"timestamp": t[keep[k]], "value": v[keep[k]], "quality": q[k][keep[k]]})
    return raw


def plant(cut_day: float | None = None) -> PlantData:
    raw = _series()
    tags = pd.DataFrame([dict(series_key=k, role=r, loop=lp, instrument_class=c, range_lo=lo, range_hi=hi, dcs_node=n)
                         for k, r, lp, c, lo, hi, n in TAGS]).set_index("series_key")
    end = T0 + timedelta(days=DAYS) if cut_day is None else T0 + timedelta(days=cut_day)
    raw = {k: df[df.timestamp <= end].reset_index(drop=True) for k, df in raw.items()}
    return PlantData("P", tags, raw, T0.to_pydatetime(), min(end, max(df.timestamp.max() for df in raw.values())))


def run_all(data):
    eps = data_quality.detect(data)
    eps += baseline.detect(data)
    eps += control_loop.detect(data, OWNER)
    return eps


def sig(eps, cut=None):
    return sorted((e.series_key, e.kind, e.start, e.direction) for e in eps if cut is None or e.start <= cut)


def test_detectors_find_the_planted_events():
    eps = run_all(plant())
    kinds = {(e.series_key, e.kind) for e in eps}
    assert ("P:TI-1", "deviation") in kinds
    assert ("P:TI-2", "stuck") in kinds
    assert ("P:TI-2", "spikes") in kinds
    assert ("P:LI-3", "outage") in kinds and ("P:XC-1.PV", "outage") in kinds
    assert ("P:XC-1.OP", "saturation") in kinds
    assert ("P:XC-1.PV", "oscillation") in kinds
    assert ("P:XV-1.POS", "valve_tracking") in kinds
    # The inventory ramp and the setpoint step are normal operation, not deviations.
    assert not [e for e in eps if e.kind == "deviation" and e.series_key in ("P:LI-3", "P:XC-1.PV")]
    outage = [e for e in eps if e.kind == "outage"]
    assert len({e.group for e in outage}) == 1                  # one outage on node N2
    ti1 = next(e for e in eps if e.series_key == "P:TI-1")
    assert ti1.start > (T0 + timedelta(days=6)).to_pydatetime() and ti1.direction == "up"


@pytest.mark.parametrize("cut_day", [4.2, 5.6, 6.8, 7.2, 8.5])
def test_every_detector_is_causal(cut_day):
    """Findings dated before a cut are identical whether or not later data exists (all detectors, one grid step
    of margin for bucket edges)."""
    cut = (T0 + timedelta(days=cut_day) - timedelta(minutes=10)).to_pydatetime()
    full = sig(run_all(plant()), cut)
    part = sig(run_all(plant(cut_day)), cut)
    assert full == part
    assert {k for k, *_ in full} or cut_day < 4.5


def test_spikes_do_not_reach_baseline():
    data = plant()
    data_quality.detect(data)
    assert not [e for e in baseline.detect(data) if e.series_key == "P:TI-2"]


def _topo():
    return explain.Topology(
        owner={"A:FC-1.SP": "eq:A:FV-1", "A:TI-9": "eq:A:E-9", "B:FI-1": "eq:B:K-1", "B:XC-2.SP": "eq:B:V-2"},
        unit_of={"eq:A:FV-1": "unit:A:u1", "eq:A:K-1": "unit:A:u1", "eq:A:E-9": "unit:A:u2",
                 "eq:A:E-8": "unit:A:u3", "eq:B:K-1": "unit:B:u1", "eq:B:V-2": "unit:B:u2"},
        downstream={"eq:A:K-1": {"eq:A:K-1", "eq:A:E-9"}, "eq:A:FV-1": {"eq:A:FV-1"}, "eq:A:E-9": {"eq:A:E-9"},
                    "eq:A:E-8": {"eq:A:E-8"}},
        feeders={"B": ["A"]},
        tag_ids={"A:FC-1.SP": "tag:A:FC-1.SP", "B:FI-1": "tag:B:FI-1", "B:XC-2.SP": "tag:B:XC-2.SP"})


def ev(key, hours, prev=1.0, val=2.0):
    return OperatorEvent(series_key=key, timestamp=(T0 + timedelta(hours=hours)).to_pydatetime(), previous=prev,
                         value=val)


def at(hours):
    return (T0 + timedelta(hours=hours)).to_pydatetime()


def test_operator_action_explains_alerts():
    topo, cfg = _topo(), explain.ExplainConfig()
    acts = [ev("A:FC-1.SP", 10)]
    # Rule B: downstream of the event's unit, within the response window.
    why = explain.explain_local(["eq:A:E-9"], at(12), acts, topo, cfg)
    assert why.kind == "expected_response" and why.targets[0][0] == "tag:A:FC-1.SP"
    assert why.targets[0][1]["lag_minutes"] == 120
    assert explain.explain_local(["eq:A:E-9"], at(30), acts, topo, cfg) is None       # too late
    assert explain.explain_local(["eq:A:E-8"], at(12), acts, topo, cfg) is None       # not downstream
    assert explain.explain_local(["eq:A:E-9"], at(9), acts, topo, cfg) is None        # before the event
    # Rule A: same equipment, change still in force, for `in_force_for` (24 h).
    assert explain.explain_local(["eq:A:FV-1"], at(30), acts, topo, cfg) is not None
    assert explain.explain_local(["eq:A:FV-1"], at(100), acts, topo, cfg) is None
    assert explain.explain_local(["eq:A:FV-1"], at(30), acts + [ev("A:FC-1.SP", 20, 2, 1)], topo, cfg) is not None
    assert explain.explain_local(["eq:A:FV-1"], at(30), acts, topo, cfg, allow_in_force=False) is None


def test_cascade_setpoints_are_not_operator_actions():
    busy = [ev("A:FC-1.SP", h / 4) for h in range(200)]
    rare = [ev("A:TI-9", 30)]
    out = explain.operator_actions(busy + rare, explain.ExplainConfig())
    assert [e.series_key for e in out] == ["A:TI-9"]


def test_cross_plant_attribution():
    topo, cfg = _topo(), explain.ExplainConfig()
    acts = {"A": [ev("A:FC-1.SP", 10)], "B": []}
    alerts = {"A": [("alert:ALR-000002", at(10.5), "control_loop"), ("alert:ALR-000001", at(11), "process")]}
    why = explain.explain_cross_plant("B", at(12), acts, alerts, topo, cfg)
    assert why.kind == "upstream_plant"
    assert [t for t, _ in why.targets] == ["tag:A:FC-1.SP", "alert:ALR-000001"]   # process alert preferred
    assert explain.explain_cross_plant("B", at(30), acts, alerts, topo, cfg) is None
    assert explain.explain_cross_plant("A", at(12), acts, alerts, topo, cfg) is None  # nothing feeds A


def test_remaining_life_extrapolates_a_trend():
    data = plant()
    when = (T0 + timedelta(days=9)).to_pydatetime()                # ramp of 5/day since day 6, now at 65
    est = rul.estimate(data, "P:TI-1", "tag:P:TI-1", "up", when, rul.RulConfig(limit_frac=0.2))
    assert est.rate_per_day == pytest.approx(5, rel=0.1)
    assert est.limit == pytest.approx(70, abs=0.5)                # baseline 50 + 20 % of a 0-100 range
    assert est.hours_left == pytest.approx(24, rel=0.15)
    assert est.reaches_limit_at > when
    past = rul.estimate(data, "P:TI-1", "tag:P:TI-1", "up", when)  # default limit 60: already past it
    assert past.limit == pytest.approx(60, abs=0.5) and past.hours_left == 0.0
    flat = rul.estimate(data, "P:TI-2", "tag:P:TI-2", "up", when)
    assert flat.hours_left is None or flat.hours_left > 24 * 30
