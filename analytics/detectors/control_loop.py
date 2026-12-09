"""Control-loop checks. Generic: loops and valves come from the tag dictionary (roles PV/SP/OP/MODE, `loop`, and
valve-position indicators), never from tag names.

- Saturation: the controller output sits at a limit of its range (within `sat_frac`) for `sat_sustain` while the
  loop is in automatic. The loop has lost its margin. Direction: 'up' at the high limit, 'down' at the low one.
- Oscillation: the control error PV - SP swings regularly around zero: in a trailing `osc_window`, at least
  `osc_min_half_cycles` crossings of a +-band (`osc_band` x the error's baseline spread), with regular spacing
  (coefficient of variation of the half-periods below `osc_max_cv`).
- Valve tracking: the valve position stops following the controller output (stiction, a sticking positioner):
  the trailing mean of |OP - position| rises `track_z` baseline spreads above its baseline mean for
  `track_sustain`. Position and output are paired when they sit on the same equipment.

Causal: everything at grid time T uses data up to T; baselines come from the baseline window only.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

import numpy as np
import pandas as pd

from analytics.data import PlantData, loop_parts
from analytics.detectors.baseline import TagEpisode


@dataclass(frozen=True)
class ControlLoopConfig:
    step: str = "1min"
    baseline: timedelta = timedelta(days=3)
    sat_frac: float = 0.02
    sat_sustain: timedelta = timedelta(minutes=30)
    sat_clear: timedelta = timedelta(minutes=30)
    osc_window: timedelta = timedelta(hours=4)
    osc_every: timedelta = timedelta(minutes=30)
    osc_band: float = 3.0
    osc_min_half_cycles: int = 10
    osc_max_cv: float = 0.4
    osc_sustain: int = 2                 # consecutive evaluations
    track_window: timedelta = timedelta(hours=2)
    track_z: float = 5.0
    track_sustain: timedelta = timedelta(hours=1)
    track_clear: timedelta = timedelta(hours=2)
    track_min: float = 0.5               # % of range: ignore mismatches smaller than this


def _runs(flag: pd.Series, sustain: timedelta, clear: timedelta) -> list[tuple[pd.Timestamp, pd.Timestamp | None]]:
    """Episodes of a boolean grid series: on after `sustain` of True, off after `clear` of False."""
    step = flag.index.freq or (flag.index[1] - flag.index[0])
    n_on, n_off = max(1, int(sustain / step)), max(1, int(clear / step))
    out, active, run_on, run_off, start = [], False, 0, 0, None
    for t, f in zip(flag.index, flag.to_numpy()):
        if not active:
            run_on = run_on + 1 if f else 0
            if run_on >= n_on:
                active, run_off, start = True, 0, t
        else:
            run_off = run_off + 1 if not f else 0
            if run_off >= n_off:
                out.append((start, t))
                active, run_on = False, 0
    if active:
        out.append((start, None))
    return out


def _owner_pairs(data: PlantData, owner: dict[str, str]) -> list[tuple[str, str]]:
    """(OP key, valve position key) on the same equipment."""
    pos = [k for k, r in data.tags.iterrows() if r.role == "IND" and r.instrument_class == "valve"]
    pairs = []
    for op in data.keys(("OP",)):
        same = [p for p in pos if owner.get(p) is not None and owner.get(p) == owner.get(op)]
        if len(same) == 1:
            pairs.append((op, same[0]))
    return pairs


def detect(data: PlantData, owner: dict[str, str], cfg: ControlLoopConfig = ControlLoopConfig()
           ) -> list[TagEpisode]:
    """owner: series_key -> equipment id (to pair valve positions with controller outputs)."""
    out: list[TagEpisode] = []
    base_end = data.base_end(cfg.baseline)
    for loop, parts in loop_parts(data).items():
        mode = data.last_on_grid(parts["MODE"], cfg.step) if "MODE" in parts else None
        auto = (mode >= 0.5) if mode is not None else pd.Series(True, index=data.grid(cfg.step))
        if "OP" in parts:
            out += _saturation(data, parts["OP"], auto, base_end, cfg)
        if "PV" in parts and "SP" in parts:
            out += _oscillation(data, parts["PV"], parts["SP"], auto, base_end, cfg)
    for op, pos in _owner_pairs(data, owner):
        out += _tracking(data, op, pos, base_end, cfg)
    return sorted(out, key=lambda e: (e.start, e.series_key))


def _saturation(data, op_key, auto, base_end, cfg) -> list[TagEpisode]:
    op = data.last_on_grid(op_key, cfg.step)
    lo, hi = data.tags.loc[op_key, ["range_lo", "range_hi"]]
    lo = 0.0 if pd.isna(lo) else lo
    hi = 100.0 if pd.isna(hi) else hi
    band = cfg.sat_frac * (hi - lo)
    out = []
    for side, flag in (("up", op >= hi - band), ("down", op <= lo + band)):
        flag = (flag & auto & (op.index >= base_end)).fillna(False)
        for s, e in _runs(flag, cfg.sat_sustain, cfg.sat_clear):
            out.append(TagEpisode(op_key, s.to_pydatetime(), e.to_pydatetime() if e is not None else None, side,
                                  peak_z=0.0, kind="saturation", category="control_loop",
                                  detail=f"output at its {'high' if side == 'up' else 'low'} limit"))
    return out


def _half_periods(e: np.ndarray, band: float) -> list[int]:
    """Sample counts between successive crossings of +-band (hysteresis)."""
    state, last, out = 0, None, []
    for i, v in enumerate(e):
        s = 1 if v > band else (-1 if v < -band else 0)
        if s and s != state:
            if state and last is not None:
                out.append(i - last)
            state, last = s, i
    return out


def _oscillation(data, pv_key, sp_key, auto, base_end, cfg) -> list[TagEpisode]:
    err = (data.last_on_grid(pv_key, cfg.step) - data.last_on_grid(sp_key, cfg.step))
    base = err[data.in_base(err.index, cfg.baseline)].dropna()
    if len(base) < 100:
        return []
    spread = max(float(base.std()), 1e-6)
    win = int(cfg.osc_window / pd.Timedelta(cfg.step))
    every = int(cfg.osc_every / pd.Timedelta(cfg.step))
    vals, idx = err.to_numpy(), err.index
    flags = []
    for i in range(win, len(vals), every):
        t = idx[i]
        w = vals[i - win + 1:i + 1]
        if t < base_end or np.isnan(w).mean() > 0.2 or not auto.iloc[i]:
            flags.append((t, False))
            continue
        w = w[~np.isnan(w)]
        hp = _half_periods(w - w.mean(), cfg.osc_band * spread)
        ok = len(hp) >= cfg.osc_min_half_cycles and np.std(hp) / max(np.mean(hp), 1) < cfg.osc_max_cv
        flags.append((t, ok))
    if not flags:
        return []
    flag = pd.Series([f for _, f in flags], index=pd.DatetimeIndex([t for t, _ in flags]))
    out = []
    for s, e in _runs(flag, cfg.osc_every * cfg.osc_sustain, cfg.osc_every * cfg.osc_sustain):
        out.append(TagEpisode(pv_key, s.to_pydatetime(), e.to_pydatetime() if e is not None else None,
                              "oscillating", peak_z=0.0, kind="oscillation", category="control_loop",
                              detail="loop oscillating"))
    return out


def _tracking(data, op_key, pos_key, base_end, cfg) -> list[TagEpisode]:
    op, pos = data.last_on_grid(op_key, cfg.step), data.last_on_grid(pos_key, cfg.step)
    win = int(cfg.track_window / pd.Timedelta(cfg.step))
    m = (op - pos).abs().rolling(win, min_periods=win // 2).mean()
    base = m[data.in_base(m.index, cfg.baseline)].dropna()
    if len(base) < 100:
        return []
    mean, spread = float(base.mean()), max(float(base.std()), 1e-6)
    z = (m - mean) / spread
    flag = ((z > cfg.track_z) & (m - mean > cfg.track_min) & (m.index >= base_end)).fillna(False)
    out = []
    for s, e in _runs(flag, cfg.track_sustain, cfg.track_clear):
        out.append(TagEpisode(pos_key, s.to_pydatetime(), e.to_pydatetime() if e is not None else None,
                              "oscillating", peak_z=float(z.loc[s]), z_at_start=float(z.loc[s]),
                              kind="valve_tracking", category="control_loop",
                              detail="valve position not following the controller output"))
    return out
