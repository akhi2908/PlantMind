"""Baseline-deviation detector. Generic: works on any tag of any plant.

For each tag: resample to the mean of good values per `step`, learn mean and spread over a baseline window
at the start of the data ("known good" period), smooth with an EWMA, and flag the tag when the smoothed
z-score stays beyond `z_on` for `sustain`. It clears after staying below `z_off` for `clear_after`.

Causal by construction: every quantity at time t uses only data at or before t (EWMA and trailing windows;
the baseline window lies wholly before any time it is used). tests/test_analytics.py checks this.
"""
from __future__ import annotations

from dataclasses import dataclass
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


@dataclass
class TagEpisode:
    series_key: str
    start: datetime                    # when the condition was confirmed (after `sustain`)
    end: datetime | None               # cleared time, None if still active at the end of the data
    direction: str                     # 'up' or 'down'
    peak_z: float


def zscores(wide: pd.DataFrame, spans: dict[str, float], cfg: BaselineConfig) -> pd.DataFrame:
    """wide: index timestamp (regular grid), one column per series_key. spans: {key: range_hi - range_lo}."""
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


def episodes(z: pd.DataFrame, cfg: BaselineConfig) -> list[TagEpisode]:
    step = pd.Timedelta(cfg.step)
    n_on = max(1, int(pd.Timedelta(cfg.sustain) / step))
    n_off = max(1, int(pd.Timedelta(cfg.clear_after) / step))
    out: list[TagEpisode] = []
    for key in z.columns:
        s = z[key].to_numpy()
        times = z.index
        active, run_on, run_off, ep = False, 0, 0, None
        for i, v in enumerate(s):
            if np.isnan(v):
                run_on = 0
                continue
            if not active:
                run_on = run_on + 1 if abs(v) > cfg.z_on else 0
                if run_on >= n_on:
                    active, run_off = True, 0
                    ep = TagEpisode(key, times[i].to_pydatetime(), None, "up" if v > 0 else "down", abs(v))
            else:
                ep.peak_z = max(ep.peak_z, abs(v))
                run_off = run_off + 1 if abs(v) < cfg.z_off else 0
                if run_off >= n_off:
                    ep.end = times[i].to_pydatetime()
                    out.append(ep)
                    active, run_on = False, 0
        if active:
            out.append(ep)
    return sorted(out, key=lambda e: (e.start, e.series_key))
