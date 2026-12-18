"""Analytics settings: the core defaults (today's tuning) overridden by the pack's `analytics:` section.

Each detector keeps its own frozen config dataclass with the defaults; `from_settings` applies a plant's pack
settings (`shared.packs.analytics_settings`) on top, field by field. Settings left unset keep the default.
"""
from __future__ import annotations

from dataclasses import dataclass, field, fields, replace
from datetime import timedelta

from analytics import explain, rul
from analytics.detectors import control_loop, data_quality
from analytics.detectors.baseline import BaselineConfig
from shared.schema.pack import OperatingState, PlantAnalytics


@dataclass(frozen=True)
class AlertConfig:
    merge_gap: timedelta = timedelta(hours=2)          # episodes on the same equipment closer than this: one alert
    evidence_memory: timedelta = timedelta(hours=6)    # episodes that cleared this recently still count as evidence
    high_severity_z: float = 8.0                       # |z| at confirmation for a high-severity alert
    seam_quiet: timedelta = timedelta(hours=2)         # alerts this soon after a site-wide seam are dropped


@dataclass(frozen=True)
class CaseConfig:
    threshold: float = 0.5                             # open or join a case at this best-suggestion confidence
    window: timedelta = timedelta(days=2)


@dataclass
class AnalyticsConfig:
    baseline: BaselineConfig = field(default_factory=BaselineConfig)
    data_quality: data_quality.DataQualityConfig = field(default_factory=data_quality.DataQualityConfig)
    control_loop: control_loop.ControlLoopConfig = field(default_factory=control_loop.ControlLoopConfig)
    alerts: AlertConfig = field(default_factory=AlertConfig)
    cases: CaseConfig = field(default_factory=CaseConfig)
    explain: explain.ExplainConfig = field(default_factory=explain.ExplainConfig)
    rul: rul.RulConfig = field(default_factory=rul.RulConfig)
    operating_states: list[OperatingState] = field(default_factory=list)


def _step(td: timedelta) -> str:
    """A grid step as a pandas frequency string."""
    sec = int(td.total_seconds())
    return f"{sec // 60}min" if sec % 60 == 0 else f"{sec}s"


def _apply(cfg, settings, steps: tuple[str, ...] = ()):
    over = {}
    names = {f.name for f in fields(cfg)}       # every pack setting must map onto a core setting
    for k, v in settings.model_dump(exclude_none=True).items():
        if isinstance(v, dict):
            continue
        if k not in names:
            raise ValueError(f"pack setting {k!r} has no counterpart in {type(cfg).__name__}")
        over[k] = _step(v) if k in steps else v
    return replace(cfg, **over) if over else cfg


def from_settings(s: PlantAnalytics | None, base: AnalyticsConfig | None = None) -> AnalyticsConfig:
    base = base or AnalyticsConfig()
    if s is None:
        return base
    bl = _apply(base.baseline, s.baseline, steps=("step",))
    if s.baseline.by_class is not None:
        bl = replace(bl, by_class={c: o.model_dump(exclude_none=True) for c, o in s.baseline.by_class.items()})
    return AnalyticsConfig(
        baseline=bl,
        data_quality=_apply(base.data_quality, s.data_quality),
        control_loop=_apply(base.control_loop, s.control_loop, steps=("step",)),
        alerts=_apply(base.alerts, s.alerts),
        cases=_apply(base.cases, s.cases),
        explain=_apply(base.explain, s.explain),
        rul=_apply(base.rul, s.remaining_life, steps=("step",)),
        operating_states=list(s.operating_states) or list(base.operating_states),
    )


def for_pack(pack, plants: list[str]) -> dict[str, AnalyticsConfig]:
    """One config per plant: pack settings, then any edits saved from the Analytics page."""
    from shared.packs import analytics_settings
    from analytics.catalog import apply_saved
    return {p: apply_saved(from_settings(analytics_settings(pack, p))) for p in plants}


def configs_for_live(conn, pack=None) -> dict[str, AnalyticsConfig]:
    """Settings for every plant with data: the pack's, else the core defaults."""
    plants = [r["plant"] for r in conn.execute("SELECT plant FROM runs ORDER BY plant").fetchall()]
    return for_pack(pack, plants) if pack is not None else {p: AnalyticsConfig() for p in plants}
