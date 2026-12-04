"""Baseline-deviation detector. Generic: works on any tag of any plant.

For each tag: put it on a regular grid (mean of good values per `step`, data-quality rejects removed), learn mean
and spread over a baseline window at the start of the data ("known good" period), smooth with an EWMA, and flag
the tag when the smoothed z-score stays beyond `z_on` for `sustain`. It clears after staying below `z_off` for
`clear_after`.

What is monitored depends on the tag's role, never its name:
- a controlled PV (its loop has a setpoint): the control error PV - SP, so a setpoint change is not a deviation;
- an integrating tag (an inventory that ramps steadily through the baseline): its rate of change;
- anything else: the value itself.
Setpoints, modes, controller outputs and valve positions are left to the control-loop checks.

Causal by construction: every quantity at time t uses only data at or before t (grid buckets end at t, EWMA and
trailing differences; the baseline window lies wholly before any time it is used). tests/test_analytics*.py
check this for every detector.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BaselineConfig:
    step: str = "10min"
    baseline: timedelta = timedelta(days=3)
    ewma_span: int = 6                 # steps (1 h at 10 min)
    z_on: float = 4.0
    z_off: float = 2.0
    sustain: timedelta = timedelta(hours=1)
    clear_after: timedelta = timedelta(hours=2)
    min_spread_frac: float = 0.002     # spread floor, as a fraction of the tag's range
    integrating_r2: float = 0.9        # a baseline this well explained by a straight line is an inventory
    rate_window: int = 6               # steps over which an integrating tag's rate is taken
    # Tuning by tag class (instrument_class from the tag dictionary), never by tag name: {class: {field: value}}
    by_class: dict[str, dict] = field(default_factory=dict)

    def for_class(self, instrument_class: str | None) -> "BaselineConfig":
        over = self.by_class.get(instrument_class or "", {})
        return replace(self, **over) if over else self


@dataclass
class TagEpisode:
    series_key: str
    start: datetime                    # when the condition was confirmed (after `sustain`)
    end: datetime | None               # cleared time, None if still active at the end of the data
    direction: str                     # 'up', 'down' or 'oscillating'
    peak_z: float                      # largest |z| up to the end of the episode
    z_at_start: float = 0.0            # |z| when confirmed: what is known at alert time
    kind: str = "deviation"            # what the detector saw, e.g. deviation, saturation, outage
    category: str = "process"          # AlertCategory value
    group: str | None = None           # episodes with the same group form one alert (e.g. one DCS node outage)
    detail: str = ""                   # short text for the alert message


def zscores(wide: pd.DataFrame, spans: dict[str, float], cfg: BaselineConfig) -> pd.DataFrame:
    """wide: index timestamp (regular grid), one column per signal. spans: {key: range_hi - range_lo}."""
    t0 = wide.index.min()
    base = wide[wide.index < t0 + cfg.baseline]
    mean = base.mean()
    spread = base.std()
    floor = pd.Series({k: cfg.min_spread_frac * max(spans.get(k) or 1.0, 1e-9) for k in wide.columns})
    spread = np.maximum(spread.fillna(0), floor)
    smooth = wide.ffill().ewm(span=cfg.ewma_span, adjust=False).mean()
    z = (smooth - mean) / spread
    z[z.index < t0 + cfg.baseline] = np.nan     # no verdicts inside the baseline window
    return z


def episodes(z: pd.DataFrame, cfg: BaselineConfig, cfg_by_key: dict[str, BaselineConfig] | None = None
             ) -> list[TagEpisode]:
    step = pd.Timedelta(cfg.step)
    out: list[TagEpisode] = []
    for key in z.columns:
        c = (cfg_by_key or {}).get(key, cfg)
        n_on = max(1, int(pd.Timedelta(c.sustain) / step))
        n_off = max(1, int(pd.Timedelta(c.clear_after) / step))
        s = z[key].to_numpy()
        times = z.index
        active, run_on, run_off, ep = False, 0, 0, None
        for i, v in enumerate(s):
            if np.isnan(v):
                run_on = 0
                continue
            if not active:
                run_on = run_on + 1 if abs(v) > c.z_on else 0
                if run_on >= n_on:
                    active, run_off = True, 0
                    ep = TagEpisode(key, times[i].to_pydatetime(), None, "up" if v > 0 else "down", abs(v),
                                    z_at_start=abs(v))
            else:
                ep.peak_z = max(ep.peak_z, abs(v))
                run_off = run_off + 1 if abs(v) < c.z_off else 0
                if run_off >= n_off:
                    ep.end = times[i].to_pydatetime()
                    out.append(ep)
                    active, run_on = False, 0
        if active:
            out.append(ep)
    return sorted(out, key=lambda e: (e.start, e.series_key))


def _integrating(base: pd.Series, cfg: BaselineConfig) -> bool:
    b = base.dropna()
    if len(b) < 10 or b.std() == 0:
        return False
    x = (b.index - b.index[0]).total_seconds().to_numpy()
    r = np.corrcoef(x, b.to_numpy())[0, 1]
    return bool(r * r >= cfg.integrating_r2)


def signals(data, cfg: BaselineConfig) -> tuple[pd.DataFrame, dict[str, float], dict[str, str]]:
    """Grid signals per monitored tag (see module doc). Returns (wide, spans, how); how[key] is what was
    monitored: 'value', 'error' or 'rate'."""
    from analytics.data import loop_parts
    loops = loop_parts(data)
    cols, spans, how = {}, {}, {}
    base_end = pd.Timestamp(data.start) + cfg.baseline
    for key in data.keys(("PV", "IND")):
        r = data.tags.loc[key]
        if r.instrument_class in ("status", "valve"):
            continue
        v = data.mean_on_grid(key, cfg.step)
        sp_key = loops.get(r.loop, {}).get("SP") if r.role == "PV" and isinstance(r.loop, str) else None
        if sp_key:
            v = v - data.last_on_grid(sp_key, cfg.step)
            how[key] = "error"
        elif _integrating(v[v.index < base_end], cfg):
            v = v.ffill().diff(cfg.rate_window)
            how[key] = "rate"
        else:
            how[key] = "value"
        cols[key] = v
        spans[key] = data.span(key)
    return pd.DataFrame(cols), spans, how


def detect(data, cfg: BaselineConfig = BaselineConfig()) -> list[TagEpisode]:
    wide, spans, how = signals(data, cfg)
    if wide.empty:
        return []
    per_key = {k: cfg.for_class(data.tags.loc[k].instrument_class) for k in wide.columns}
    eps = episodes(zscores(wide, spans, cfg), cfg, per_key)
    for e in eps:
        e.detail = {"error": "away from setpoint", "rate": "rate of change"}.get(how[e.series_key], "")
    return eps
