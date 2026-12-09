"""Data-quality checks on raw historian points: outages, stuck values, spikes. Generic: any tag of any plant.

- Outage: a bad-quality point. It lasts until the tag's next good point. Bad points on one DCS node within
  `outage_join` are one outage (one alert).
- Stuck: a measured tag (PV or indicator) records nothing new for much longer than it ever did in the baseline
  window. Historians compress, so a frozen reading shows up as missing points. Confirmed once the silence has
  lasted `stuck_factor` x the longest baseline gap (at least `stuck_min`); gaps that start at an outage don't count.
- Spike: one point far from both neighbours, with the next point (within `spike_return`) back near the previous
  one. Spikes are always removed from the data other detectors see; an alert is raised only when a tag spikes
  repeatedly (`spike_repeat` spikes within `spike_window`), which points at a transmitter or wiring problem.

Causal: each finding is dated when it can first be known (the bad point; the silence passing the threshold; the
return point after a spike). Thresholds come from the baseline window only. Removing a spike looks at most
`spike_return` ahead, less than one analytics grid step.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

import numpy as np
import pandas as pd

from analytics.data import PlantData
from analytics.detectors.baseline import TagEpisode
from shared.schema.timeseries import Quality


@dataclass(frozen=True)
class DataQualityConfig:
    baseline: timedelta = timedelta(days=3)
    outage_join: timedelta = timedelta(minutes=5)
    stuck_factor: float = 4.0
    stuck_min: timedelta = timedelta(hours=2)
    spike_return: timedelta = timedelta(minutes=5)
    spike_factor: float = 25.0           # jump vs the tag's median step in the baseline window
    spike_min_frac: float = 0.01         # and at least this fraction of the tag's range
    spike_back_frac: float = 0.2         # the return lands within this fraction of the jump from the prior value
    spike_repeat: int = 2
    spike_window: timedelta = timedelta(days=3)


def find_spikes(df: pd.DataFrame, span: float, base_end, cfg: DataQualityConfig, in_base=None) -> np.ndarray:
    """Boolean mask over df's rows: True for spike points. in_base: rows to learn from (default: before base_end)."""
    good = df.quality.to_numpy() == int(Quality.GOOD)
    v, t = df.value.to_numpy(), _naive(df.timestamp)
    mask = np.zeros(len(df), dtype=bool)
    if len(df) < 3:
        return mask
    base = np.abs(np.diff(v[(in_base if in_base is not None else t < _naive_ts(base_end)) & good]))
    step = np.median(base) if len(base) else 0.0
    thresh = max(cfg.spike_factor * step, cfg.spike_min_frac * span)
    prev, cur, nxt = v[:-2], v[1:-1], v[2:]
    jump = np.abs(cur - prev)
    back = np.abs(nxt - prev)
    quick = (t[2:] - t[1:-1]) <= np.timedelta64(cfg.spike_return)
    ok = good[:-2] & good[1:-1] & good[2:]
    mask[1:-1] = ok & quick & (jump > thresh) & (np.abs(nxt - cur) > thresh) & (back < cfg.spike_back_frac * jump)
    return mask


def detect(data: PlantData, cfg: DataQualityConfig = DataQualityConfig()) -> list[TagEpisode]:
    """Returns data-quality episodes and records spike masks in `data.dropped` for the other detectors."""
    base_end = data.base_end(cfg.baseline)
    out: list[TagEpisode] = []
    bad_points: list[tuple[pd.Timestamp, str, str, pd.Timestamp | None]] = []   # (time, node, key, end)

    for key, df in data.raw.items():
        r = data.tags.loc[key]
        t = df.timestamp
        q = df.quality.to_numpy()
        tn = _naive(t)
        good_t = tn[q == int(Quality.GOOD)]
        # outages
        for i in np.flatnonzero(q == int(Quality.BAD)):
            nxt = good_t[good_t > tn[i]]
            end = pd.Timestamp(nxt[0]).tz_localize("UTC") if len(nxt) else None
            bad_points.append((t.iloc[i], str(r.dcs_node or "unknown node"), key, end))
        # spikes
        in_base = data.in_base(t, cfg.baseline) if data.window is not None else None
        spikes = find_spikes(df, data.span(key), base_end, cfg, in_base)
        data.dropped[key] = pd.Series(spikes)
        if spikes.any():
            confirmed = [t.iloc[i + 1] for i in np.flatnonzero(spikes)]   # known at the return point
            out += _spike_episodes(key, confirmed, cfg)
        # stuck
        if r.role in ("PV", "IND") and r.instrument_class not in ("status", "valve"):
            out += _stuck(key, df, base_end, pd.Timestamp(data.end), cfg, in_base)

    out += _outages(bad_points, cfg)
    return sorted(out, key=lambda e: (e.start, e.series_key))


def _spike_episodes(key: str, times: list[pd.Timestamp], cfg: DataQualityConfig) -> list[TagEpisode]:
    eps, recent = [], []
    cur: TagEpisode | None = None
    for t in times:
        recent = [x for x in recent if t - x <= cfg.spike_window] + [t]
        if cur is not None and t <= cur.end:
            cur.end = (t + cfg.spike_window).to_pydatetime()
            cur.peak_z += 1
        elif len(recent) >= cfg.spike_repeat:
            cur = TagEpisode(key, t.to_pydatetime(), (t + cfg.spike_window).to_pydatetime(), "oscillating",
                             peak_z=len(recent), kind="spikes", category="data_quality", detail="repeated spikes")
            eps.append(cur)
    return eps


def _stuck(key: str, df: pd.DataFrame, base_end, data_end, cfg: DataQualityConfig, in_base=None
           ) -> list[TagEpisode]:
    t = df.timestamp
    gaps = t.diff()
    base_gaps = gaps[in_base if in_base is not None else t < base_end].dropna()
    if base_gaps.empty:
        return []
    limit = max(cfg.stuck_factor * base_gaps.max(), pd.Timedelta(cfg.stuck_min))
    out = []
    q = df.quality.to_numpy()
    for i in np.flatnonzero((gaps > limit).to_numpy()):
        if q[i - 1] != int(Quality.GOOD) or t.iloc[i - 1] < base_end:
            continue                                   # silence after an outage, or inside the baseline
        start = t.iloc[i - 1] + limit
        out.append(TagEpisode(key, start.to_pydatetime(), t.iloc[i].to_pydatetime(), "oscillating",
                              peak_z=gaps.iloc[i] / limit, kind="stuck", category="data_quality",
                              detail=f"no change for over {_fmt(limit)}"))
    last = len(t) - 1                                  # still silent at the end of the data
    if last >= 0 and q[last] == int(Quality.GOOD) and t.iloc[last] >= base_end and data_end - t.iloc[last] > limit:
        out.append(TagEpisode(key, (t.iloc[last] + limit).to_pydatetime(), None, "oscillating",
                              peak_z=(data_end - t.iloc[last]) / limit, kind="stuck", category="data_quality",
                              detail=f"no change for over {_fmt(limit)}"))
    return out


def _outages(bad_points, cfg: DataQualityConfig) -> list[TagEpisode]:
    out: list[TagEpisode] = []
    last: dict[str, tuple[pd.Timestamp, str]] = {}      # node -> (time of last bad point, group id)
    for t, node, key, end in sorted(bad_points, key=lambda x: (x[0], x[2])):
        prev = last.get(node)
        group = prev[1] if prev and t - prev[0] <= cfg.outage_join else f"outage:{node}:{t.isoformat()}"
        last[node] = (t, group)
        out.append(TagEpisode(key, t.to_pydatetime(), end.to_pydatetime() if end is not None else None,
                              "oscillating", peak_z=0.0, kind="outage", category="data_quality", group=group,
                              detail=f"bad quality ({node})"))
    return out


def _naive(t: pd.Series) -> np.ndarray:
    """UTC timestamps as naive datetime64 (fast numpy comparisons)."""
    return t.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy()


def _naive_ts(t) -> np.datetime64:
    return pd.Timestamp(t).tz_convert("UTC").tz_localize(None).to_datetime64()


def _fmt(td: timedelta) -> str:
    h = td.total_seconds() / 3600
    return f"{h:.0f} h" if h >= 1 else f"{h * 60:.0f} min"
