"""Plant data for analytics, read once per plant through the clock-capped read API.

Detectors work on `PlantData`: the tag dictionary plus each tag's raw points (as stored: irregular, compressed).
Helpers put a tag on a regular grid. Grid convention: the value at grid time T summarises data in (T - step, T]
(label = bucket end), so anything computed at T uses only data up to T.

Detectors learn what normal looks like from a baseline window and give verdicts only after it. By default the
window is each detector's `baseline` duration at the start of the data (batch runs). Live analytics set an explicit
`BaseWindow` instead: a learning period with exclusions (times with alerts, cases or simulator upgrades), and
verdicts from its end.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

import numpy as np
import pandas as pd

from shared.data.timeseries import TimeSeriesReader
from shared.schema.timeseries import Quality


@dataclass(frozen=True)
class BaseWindow:
    start: datetime
    end: datetime                                          # verdicts from here on
    exclude: tuple[tuple[datetime, datetime], ...] = ()    # periods not learned from


def _utc_index(times) -> pd.DatetimeIndex:
    idx = pd.DatetimeIndex(times)
    return idx.tz_localize("UTC") if idx.tz is None else idx


@dataclass
class PlantData:
    plant: str
    tags: pd.DataFrame                     # ts_tags rows, indexed by series_key
    raw: dict[str, pd.DataFrame]           # series_key -> frame(timestamp, value, quality), sorted
    start: datetime
    end: datetime
    dropped: dict[str, pd.Series] = field(default_factory=dict)   # series_key -> bool mask of points to ignore
    window: BaseWindow | None = None       # explicit baseline window (live); None: `baseline` at the start

    def base_end(self, baseline) -> pd.Timestamp:
        """Verdicts start here: the end of the baseline window."""
        return pd.Timestamp(self.window.end if self.window else pd.Timestamp(self.start) + baseline)

    def in_base(self, times, baseline) -> np.ndarray:
        """Which of `times` (index, series or array; naive means UTC) lie in the baseline window."""
        idx = _utc_index(times)
        if self.window is None:
            return np.asarray(idx < pd.Timestamp(self.start) + baseline)
        w = self.window
        ok = (idx >= pd.Timestamp(w.start)) & (idx < pd.Timestamp(w.end))
        for a, b in w.exclude:
            ok &= ~((idx >= pd.Timestamp(a)) & (idx < pd.Timestamp(b)))
        return np.asarray(ok)

    def keys(self, roles: tuple[str, ...] | None = None) -> list[str]:
        t = self.tags if roles is None else self.tags[self.tags.role.isin(roles)]
        return list(t.index)

    def span(self, key: str) -> float:
        r = self.tags.loc[key]
        lo, hi = r.range_lo, r.range_hi
        return float(hi - lo) if pd.notna(lo) and pd.notna(hi) and hi > lo else 1.0

    def good(self, key: str) -> pd.Series:
        """Good-quality values minus points flagged by data-quality checks (e.g. spikes), indexed by time."""
        df = self.raw.get(key)
        if df is None or df.empty:
            return pd.Series(dtype=float)
        ok = df.quality.to_numpy() == int(Quality.GOOD)
        if key in self.dropped:
            ok &= ~self.dropped[key].to_numpy()
        s = df[ok]
        return pd.Series(s.value.to_numpy(), index=pd.DatetimeIndex(s.timestamp))

    def grid(self, step: str) -> pd.DatetimeIndex:
        st = pd.Timedelta(step)
        t0 = pd.Timestamp(self.start).ceil(st)
        return pd.date_range(t0, pd.Timestamp(self.end).floor(st), freq=st)

    def mean_on_grid(self, key: str, step: str) -> pd.Series:
        """Mean of good values in each (T - step, T]; NaN where there is none."""
        s = self.good(key)
        idx = self.grid(step)
        if s.empty:
            return pd.Series(np.nan, index=idx)
        return s.resample(step, label="right", closed="right").mean().reindex(idx)

    def last_on_grid(self, key: str, step: str) -> pd.Series:
        """Last good value at or before each T (held), e.g. for setpoints and modes."""
        s = self.good(key)
        idx = self.grid(step)
        if s.empty:
            return pd.Series(np.nan, index=idx)
        s = s[~s.index.duplicated(keep="last")]
        return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def load_plant(reader: TimeSeriesReader, plant: str, start: datetime | None = None,
               window: BaseWindow | None = None) -> PlantData:
    """The plant's data up to the reader's cap, from `start` (default: the beginning)."""
    tags = reader.tags(plant).set_index("series_key")
    pts = reader.query(list(tags.index), start=start)
    pts["timestamp"] = pd.to_datetime(pts.timestamp, utc=True)
    pts["value"] = pts.value.astype(float)
    raw = {k: g.drop(columns="series_key").reset_index(drop=True) for k, g in pts.groupby("series_key", sort=False)}
    start = pts.timestamp.min().to_pydatetime()
    end = min(pts.timestamp.max().to_pydatetime(), reader.now())
    return PlantData(plant, tags, raw, start, end, window=window)


def loop_parts(data: PlantData) -> dict[str, dict[str, str]]:
    """Control loops: {loop: {'PV': key, 'SP': key, 'OP': key, 'MODE': key}} from the tag dictionary."""
    out: dict[str, dict[str, str]] = {}
    for key, r in data.tags.iterrows():
        if isinstance(r.loop, str) and r.loop and r.role in ("PV", "SP", "OP", "MODE"):
            out.setdefault(r.loop, {})[r.role] = key
    return out
