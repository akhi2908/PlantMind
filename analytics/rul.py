"""Remaining life: a basic trend extrapolation for degrading equipment.

At a stated plant time, fit a straight line to a tag's history over the trailing `window` and extrapolate from the
current value (mean of the last `now_window`) to a limit; a tag already past it has no time left. The limit is the
baseline mean plus `limit_frac` of the tag's range in the degrading direction (a generic action limit; pack-specific
limits can replace it later). Uses only data up to the estimate time.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from analytics.data import PlantData
from shared.schema.nodes import RemainingLife

METHOD = "linear trend to action limit v1"


@dataclass(frozen=True)
class RulConfig:
    step: str = "10min"
    window: timedelta = timedelta(hours=72)     # long enough to average out daily cycles
    now_window: timedelta = timedelta(hours=1)
    baseline: timedelta = timedelta(days=3)
    limit_frac: float = 0.10
    horizon: timedelta = timedelta(days=365)


def estimate(data: PlantData, key: str, tag_id: str, direction: str, at: datetime,
             cfg: RulConfig = RulConfig()) -> RemainingLife | None:
    if direction not in ("up", "down"):
        return None
    s = data.mean_on_grid(key, cfg.step)
    s = s[s.index <= at].dropna()
    base = s[s.index < pd.Timestamp(data.start) + cfg.baseline]
    recent = s[s.index > pd.Timestamp(at) - cfg.window]
    if len(base) < 10 or len(recent) < 10:
        return None
    sign = 1.0 if direction == "up" else -1.0
    limit = float(base.mean()) + sign * cfg.limit_frac * data.span(key)
    x = (recent.index - recent.index[-1]).total_seconds().to_numpy() / 86400.0
    slope = np.polyfit(x, recent.to_numpy(), 1)[0]
    now = float(recent[recent.index > pd.Timestamp(at) - cfg.now_window].mean())
    eta = hours = None
    if (now - limit) * sign >= 0:
        eta, hours = at, 0.0
    elif slope * sign > 0:
        days = (limit - now) / slope
        if days * 86400 <= cfg.horizon.total_seconds():
            eta, hours = at + timedelta(days=float(days)), float(days * 24)
    return RemainingLife(tag_id=tag_id, limit=round(limit, 3), estimated_at=at, reaches_limit_at=eta,
                         hours_left=None if hours is None else round(hours, 1), rate_per_day=round(float(slope), 4),
                         method=METHOD)
