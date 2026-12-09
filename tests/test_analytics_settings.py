"""Analytics settings from the pack: every setting reaches its detector, overrides take effect, known operating
states explain normal behaviour, and an operator change left in force stops hiding a later fault."""
from dataclasses import fields
from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from analytics import explain
from analytics.config import AnalyticsConfig, from_settings
from analytics.data import PlantData
from analytics.detectors import baseline
from shared.schema.pack import (AlertSettings, BaselineSettings, CaseSettings, ControlLoopSettings,
                                DataQualitySettings, ExplainSettings, OperatingState, PlantAnalytics,
                                RemainingLifeSettings)
from shared.schema.timeseries import OperatorEvent

T0 = pd.Timestamp("2026-01-05", tz="UTC")

SECTIONS = {  # pack section -> (settings model, AnalyticsConfig attribute)
    "baseline": (BaselineSettings, "baseline"),
    "data_quality": (DataQualitySettings, "data_quality"),
    "control_loop": (ControlLoopSettings, "control_loop"),
    "alerts": (AlertSettings, "alerts"),
    "cases": (CaseSettings, "cases"),
    "explain": (ExplainSettings, "explain"),
    "remaining_life": (RemainingLifeSettings, "rul"),
}


def _other(value):
    """A valid value different from a core default."""
    if isinstance(value, timedelta):
        return value + timedelta(minutes=5)
    if isinstance(value, str):                          # a grid step
        return timedelta(minutes=5) if value != "5min" else timedelta(minutes=15)
    if isinstance(value, int):
        return value + 1
    if value == 0:
        return 0.01
    return value / 2 if value <= 1 else value * 1.5


def _cases():
    default = AnalyticsConfig()
    for section, (model, attr) in SECTIONS.items():
        for name in model.model_fields:
            if name != "by_class":
                yield section, attr, name, getattr(getattr(default, attr), name)


@pytest.mark.parametrize("section,attr,name,default", list(_cases()),
                         ids=[f"{s}.{n}" for s, _, n, _ in _cases()])
def test_each_pack_setting_overrides_its_core_value(section, attr, name, default):
    new = _other(default)
    cfg = from_settings(PlantAnalytics.model_validate({section: {name: new}}))
    got = getattr(getattr(cfg, attr), name)
    assert got != default
    if name == "step":
        assert pd.Timedelta(got) == new
    else:
        assert got == new
    for other in fields(getattr(cfg, attr)):              # nothing else moved
        if other.name != name:
            assert getattr(getattr(cfg, attr), other.name) == getattr(getattr(AnalyticsConfig(), attr), other.name)


def test_every_core_setting_is_in_the_pack_format():
    for _, (model, attr) in SECTIONS.items():
        core = {f.name for f in fields(getattr(AnalyticsConfig(), attr))}
        assert core == set(model.model_fields), attr


def test_empty_settings_keep_the_defaults():
    assert from_settings(PlantAnalytics()) == AnalyticsConfig()


# ---------------------------------------------------------------- synthetic plant

def _plant(series: dict[str, np.ndarray], classes: dict[str, str], days: int) -> PlantData:
    t = pd.date_range(T0, periods=days * 1440, freq="1min")
    tags = pd.DataFrame([dict(series_key=k, role="IND", loop=None, instrument_class=classes[k], range_lo=0,
                              range_hi=1000 if classes[k] == "flow" else 100, dcs_node="N1") for k in series]
                        ).set_index("series_key")
    raw = {k: pd.DataFrame({"timestamp": t, "value": v, "quality": 0}) for k, v in series.items()}
    return PlantData("U", tags, raw, T0.to_pydatetime(), t[-1].to_pydatetime())


def _days(days):
    t = pd.date_range(T0, periods=days * 1440, freq="1min")
    return np.asarray((t - T0).total_seconds() / 86400)


def test_detection_follows_overrides():
    """A drift found with the defaults is missed with a high enough z_on, from the pack or by instrument class."""
    d = _days(8)
    rng = np.random.default_rng(3)
    data = lambda: _plant({"U:TI-1": 50 + rng.normal(0, 0.3, len(d)) + np.where(d > 5, (d - 5) * 0.3, 0)},
                          {"U:TI-1": "temperature"}, 8)
    assert baseline.detect(data(), AnalyticsConfig().baseline)
    high = from_settings(PlantAnalytics.model_validate({"baseline": {"z_on": 1000}}))
    assert not baseline.detect(data(), high.baseline)
    by_class = from_settings(PlantAnalytics.model_validate(
        {"baseline": {"by_class": {"temperature": {"z_on": 1000}}}}))
    assert not baseline.detect(data(), by_class.baseline)


SHIPMENT = OperatingState.model_validate({
    "id": "export", "name": "Export", "when": {"tag": "FI-5", "above": 100}, "hold": "12h",
    "explains": ["LI-0", "FI-5"]})


def _topo():
    owner = {"U:FI-5": "eq:U:T-1", "U:LI-0": "eq:U:T-1", "U:TI-7": "eq:U:T-1"}
    return explain.Topology(owner=owner, unit_of={"eq:U:T-1": "unit:U:u"}, downstream={"eq:U:T-1": {"eq:U:T-1"}},
                            feeders={}, tag_ids={k: "tag:" + k for k in owner})


def test_operating_state_explains_its_tags_only():
    d = _days(10)
    rng = np.random.default_rng(5)
    ship = (d >= 6) & (d < 6 + 25 / 24)                                   # one 25 h loading
    flow = np.abs(rng.normal(8, 5, len(d))) + np.where(ship, 600, 0)      # idle: a few t/h of noise, never 0
    level = 80 - np.cumsum(np.where(ship, 600 / 1440 / 15000 * 100 * 0.6, 0)) + rng.normal(0, 0.05, len(d))
    temp = 20 + rng.normal(0, 0.2, len(d))
    data = _plant({"U:FI-5": flow, "U:LI-0": level, "U:TI-7": temp},
                  {"U:FI-5": "flow", "U:LI-0": "level", "U:TI-7": "temperature"}, 10)
    periods = explain.state_periods(data, [SHIPMENT])
    assert len(periods) == 1                                              # idle noise never counts
    p = periods[0]
    assert abs((p.start - (T0 + timedelta(days=6)).to_pydatetime()).total_seconds()) <= 600
    assert abs((p.end - (T0 + timedelta(days=6, hours=25)).to_pydatetime()).total_seconds()) <= 600
    # The detectors see the export (LI-0 and FI-5 move); the state explains those alerts and nothing else.
    eps = baseline.detect(data)
    moved = {e.series_key for e in eps}
    assert {"U:FI-5", "U:LI-0"} & moved and "U:TI-7" not in moved
    topo = _topo()
    during = (T0 + timedelta(days=6, hours=3)).to_pydatetime()
    why = explain.explain_state({"U:LI-0", "U:FI-5"}, during, periods, topo)
    assert why.kind == "expected_response" and why.targets[0][0] == "tag:U:FI-5"
    assert why.targets[0][1]["kind"] == "operating_state" and why.targets[0][1]["state"] == "export"
    assert explain.explain_state({"U:LI-0", "U:TI-7"}, during, periods, topo) is None    # TI-7 isn't explained
    after = (T0 + timedelta(days=7, hours=10)).to_pydatetime()                         # within hold
    assert explain.explain_state({"U:LI-0"}, after, periods, topo) is not None
    later = (T0 + timedelta(days=8)).to_pydatetime()
    assert explain.explain_state({"U:LI-0"}, later, periods, topo) is None
    before = (T0 + timedelta(days=5, hours=23)).to_pydatetime()
    assert explain.explain_state({"U:LI-0"}, before, periods, topo) is None


def test_operating_state_is_causal():
    d = _days(10)
    ship = (d >= 6) & (d < 7)
    data = _plant({"U:FI-5": 8 + np.where(ship, 600, 0)}, {"U:FI-5": "flow"}, 10)
    cut = _plant({"U:FI-5": 8 + np.where(ship, 600, 0)}, {"U:FI-5": "flow"}, 10)
    cut.raw = {k: v.iloc[: int(6.5 * 1440)] for k, v in cut.raw.items()}
    cut.end = cut.raw["U:FI-5"].timestamp.iloc[-1].to_pydatetime()
    full, part = explain.state_periods(data, [SHIPMENT]), explain.state_periods(cut, [SHIPMENT])
    assert [p.start for p in full] == [p.start for p in part] and part[0].end is None


def test_fault_after_a_change_left_in_force_is_not_hidden():
    """A setpoint on an exchanger is changed on day 4 and left changed; a real fault develops on the same
    exchanger from day 7. Rule A used to explain it forever; now the change stops explaining after 24 h."""
    d = _days(10)
    rng = np.random.default_rng(7)
    temp = 50 + rng.normal(0, 0.3, len(d)) + np.where(d > 7, (d - 7) * 4, 0)
    data = _plant({"U:TI-7": temp}, {"U:TI-7": "temperature"}, 10)
    fault = [e for e in baseline.detect(data) if e.series_key == "U:TI-7"]
    assert fault and fault[0].start > (T0 + timedelta(days=7)).to_pydatetime()
    change = OperatorEvent(series_key="U:FI-5", timestamp=(T0 + timedelta(days=4)).to_pydatetime(),
                           previous=10.0, value=12.0)
    topo, cfg = _topo(), explain.ExplainConfig()
    assert explain.explain_local(["eq:U:T-1"], fault[0].start, [change], topo, cfg) is None
    # The old rule (no expiry) hid it.
    forever = explain.ExplainConfig(in_force_for=timedelta(days=365))
    assert explain.explain_local(["eq:U:T-1"], fault[0].start, [change], topo, forever) is not None
    # A response soon after the change is still explained by rule A.
    soon = (T0 + timedelta(days=4, hours=20)).to_pydatetime()
    assert explain.explain_local(["eq:U:T-1"], soon, [change], topo, cfg) is not None
    # And the expiry comes from the pack.
    pack_cfg = from_settings(PlantAnalytics.model_validate({"explain": {"in_force_for": "30d"}}))
    assert explain.explain_local(["eq:U:T-1"], fault[0].start, [change], topo, pack_cfg.explain) is not None
