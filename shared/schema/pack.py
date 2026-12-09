"""Plant pack file formats. A pack is config and data under packs/<name>/:

    pack.yaml                 PackManifest: site, plants (with their simulator run), plant-to-plant feeds
    registry/<PLANT>.yaml     PlantRegistry: units > equipment > components, each with its tags
    failure_modes.yaml        FailureModesFile: process-specific failure modes and detection signatures
    kpis.yaml                 KpisFile: KPIs as expressions over tags (optional)

`pack.yaml` may hold an `analytics:` section (AnalyticsSection): detector settings, alert and case rules, and known
operating states, site-wide (`defaults`) or per plant. Anything left out keeps the core default.

Tags are written as historian names without the plant prefix (e.g. 'TI-404'); the loader adds the plant
code. Items may carry `sources` and `confidence` (filled by the onboarding agent for review).
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from shared.schema.nodes import Criticality, Severity


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class Draftable(_Strict):
    sources: list[str] = Field(default_factory=list, description="Where this item came from (onboarding)")
    confidence: float | None = Field(default=None, ge=0, le=1, description="Onboarding agent's confidence")


# ---------- pack.yaml ----------

class SiteSpec(_Strict):
    id: str
    name: str
    location: str | None = None


class PlantSpec(_Strict):
    code: str = Field(description="Plant code = site-historian prefix, e.g. AMM")
    name: str
    adapter: str = Field(default="plantsim", description="Simulator adapter name")
    run_env: str = Field(description="Environment variable holding the run folder path")
    not_settable: list[str] = Field(default_factory=list, description=(
        "Tags of this plant that proposals must not target, e.g. a setpoint a controller rewrites every scan"))


class FeedSpec(_Strict):
    """A plant-to-plant feed. `from_equipment` / `to_equipment` (equipment ids in the from / to plant's registry)
    pin it to equipment where the registry has it; leave one out when that end isn't modelled."""
    from_plant: str = Field(alias="from")
    to_plant: str = Field(alias="to")
    what: str
    from_equipment: str | None = None
    to_equipment: str | None = None


class SimulatorPin(_Strict):
    """The simulator releases this pack was checked against. A snapshot of each plant's tags.csv from those releases
    sits in tests/fixtures/simulator/<release>/, and a contract test holds the pack to it."""
    core: str = Field(description="Release tag of the shared simulator core")
    plants: dict[str, str] = Field(description="Plant code -> release tag of that plant's simulator")


_DURATION = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(s|min|h|d)\s*$")
_UNIT_S = {"s": 1, "min": 60, "h": 3600, "d": 86400}


def _duration(v):
    """'90s', '30min', '2h', '3d', or a number of seconds."""
    if isinstance(v, str):
        m = _DURATION.match(v)
        if not m:
            raise ValueError(f"duration {v!r}: write a number and s, min, h or d (e.g. 30min, 2h, 3d)")
        return timedelta(seconds=float(m[1]) * _UNIT_S[m[2]])
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return timedelta(seconds=v)
    return v


Duration = Annotated[timedelta, BeforeValidator(_duration)]


class _Settings(_Strict):
    """Every field is optional: a field left out keeps the core default (today's tuning)."""


class BaselineClassSettings(_Settings):
    ewma_span: int | None = Field(default=None, ge=1)
    z_on: float | None = Field(default=None, gt=0)
    z_off: float | None = Field(default=None, ge=0)
    sustain: Duration | None = None
    clear_after: Duration | None = None
    min_spread_frac: float | None = Field(default=None, gt=0)
    min_deviation_frac: float | None = Field(default=None, ge=0, description=(
        "Values and control errors closer than this fraction of the range to normal are never flagged"))


class BaselineSettings(BaselineClassSettings):
    step: Duration | None = Field(default=None, description="Analytics grid step")
    baseline: Duration | None = Field(default=None, description="Known-good window at the start of the data")
    integrating_r2: float | None = Field(default=None, gt=0, le=1)
    rate_window: int | None = Field(default=None, ge=1, description="Steps over which an inventory's rate is taken")
    by_class: dict[str, BaselineClassSettings] | None = Field(
        default=None, description="Overrides by instrument class (from the tag dictionary), never by tag name")


class DataQualitySettings(_Settings):
    baseline: Duration | None = None
    outage_join: Duration | None = None
    stuck_factor: float | None = Field(default=None, gt=0)
    stuck_min: Duration | None = None
    spike_return: Duration | None = None
    spike_factor: float | None = Field(default=None, gt=0)
    spike_min_frac: float | None = Field(default=None, ge=0)
    spike_back_frac: float | None = Field(default=None, gt=0)
    spike_repeat: int | None = Field(default=None, ge=1)
    spike_window: Duration | None = None


class ControlLoopSettings(_Settings):
    step: Duration | None = None
    baseline: Duration | None = None
    sat_frac: float | None = Field(default=None, ge=0, lt=0.5)
    sat_sustain: Duration | None = None
    sat_clear: Duration | None = None
    osc_window: Duration | None = None
    osc_every: Duration | None = None
    osc_band: float | None = Field(default=None, gt=0)
    osc_min_half_cycles: int | None = Field(default=None, ge=1)
    osc_max_cv: float | None = Field(default=None, gt=0)
    osc_sustain: int | None = Field(default=None, ge=1, description="Consecutive evaluations")
    track_window: Duration | None = None
    track_z: float | None = Field(default=None, gt=0)
    track_sustain: Duration | None = None
    track_clear: Duration | None = None
    track_min: float | None = Field(default=None, ge=0)


class AlertSettings(_Settings):
    merge_gap: Duration | None = Field(default=None, description="Episodes on one equipment closer than this are "
                                                                 "one alert")
    evidence_memory: Duration | None = Field(default=None, description="Episodes cleared this recently still count "
                                                                       "as matching evidence")
    high_severity_z: float | None = Field(default=None, gt=0, description="|z| at confirmation for high severity")
    seam_quiet: Duration | None = Field(default=None, description=(
        "Alerts starting this soon after a site-wide journal entry (a simulator upgrade seam) are dropped"))


class CaseSettings(_Settings):
    threshold: float | None = Field(default=None, ge=0, le=1, description="Best suggestion's confidence needed to "
                                                                          "open or join a case")
    window: Duration | None = Field(default=None, description="Alerts this close to a case's opening join it")


class ExplainSettings(_Settings):
    response_window: Duration | None = None
    cross_window: Duration | None = None
    max_changes_per_day: int | None = Field(default=None, ge=1)
    learn: Duration | None = None
    in_force_for: Duration | None = Field(default=None, description="How long an operator change left in force "
                                                                    "keeps explaining alerts on its equipment")


class RemainingLifeSettings(_Settings):
    step: Duration | None = None
    window: Duration | None = None
    now_window: Duration | None = None
    baseline: Duration | None = None
    limit_frac: float | None = Field(default=None, gt=0)
    horizon: Duration | None = None


class StateCondition(_Strict):
    """When a known operating state holds: one tag of the plant above or below a value."""
    tag: str
    above: float | None = None
    below: float | None = None

    @model_validator(mode="after")
    def _one_bound(self):
        if (self.above is None) == (self.below is None):
            raise ValueError(f"state condition on {self.tag}: give exactly one of above, below")
        return self


class OperatingState(_Strict):
    """Normal plant behaviour that moves some tags (e.g. a product dispatch). Alerts whose tags are all in `explains`
    and that start while the state holds, or within `hold` after it ends, are expected responses."""
    id: str
    name: str
    description: str | None = None
    when: StateCondition
    hold: Duration = Field(default=timedelta(0), description="How long after the state ends it still explains")
    explains: list[str] = Field(min_length=1, description="Tags of the plant whose changes the state explains")


class AnalyticsSettings(_Settings):
    baseline: BaselineSettings = Field(default_factory=BaselineSettings)
    data_quality: DataQualitySettings = Field(default_factory=DataQualitySettings)
    control_loop: ControlLoopSettings = Field(default_factory=ControlLoopSettings)
    alerts: AlertSettings = Field(default_factory=AlertSettings)
    cases: CaseSettings = Field(default_factory=CaseSettings)
    explain: ExplainSettings = Field(default_factory=ExplainSettings)
    remaining_life: RemainingLifeSettings = Field(default_factory=RemainingLifeSettings)


class PlantAnalytics(AnalyticsSettings):
    operating_states: list[OperatingState] = Field(default_factory=list)


class LiveAnalyticsSettings(_Settings):
    """Live analytics (a live database): baseline versions and the schedule."""
    first_baseline: Duration | None = Field(default=None, description="Learned from the start of live data")
    refresh: Duration | None = Field(default=None, description="A new baseline version this often")
    learn: Duration | None = Field(default=None, description="Each refresh learns from this much recent data")
    exclude_pad: Duration | None = Field(default=None, description="Also left out before each alert or case")
    every: Duration | None = Field(default=None, description="How often live analytics run")
    min_deviation_frac: float | None = Field(default=None, ge=0, description=(
        "Live data only: values and control errors closer than this fraction of the range to normal are never "
        "flagged (e.g. transmitter recalibration steps)"))


class AnalyticsSection(_Strict):
    """Analytics behaviour for this pack. `defaults` apply to every plant; `plants` override them field by field."""
    defaults: AnalyticsSettings = Field(default_factory=AnalyticsSettings)
    plants: dict[str, PlantAnalytics] = Field(default_factory=dict)
    live: LiveAnalyticsSettings = Field(default_factory=LiveAnalyticsSettings)


class PackManifest(_Strict):
    name: str
    title: str
    site: SiteSpec
    plants: list[PlantSpec]
    feeds: list[FeedSpec] = Field(default_factory=list)
    simulator: SimulatorPin | None = None
    analytics: AnalyticsSection = Field(default_factory=AnalyticsSection)


# ---------- registry/<PLANT>.yaml ----------

class ComponentSpec(Draftable):
    id: str
    name: str
    type: str
    tags: list[str] = Field(default_factory=list)


class EquipmentSpec(Draftable):
    id: str = Field(description="Equipment number, e.g. from the P&ID")
    name: str
    equipment_class: str = Field(alias="class", description="Code from shared/standard/equipment_classes.yaml")
    criticality: Criticality = Criticality.MEDIUM
    install_date: date | None = None
    tags: list[str] = Field(default_factory=list)
    components: list[ComponentSpec] = Field(default_factory=list)


class UnitSpec(Draftable):
    id: str
    name: str
    function: str | None = None
    equipment: list[EquipmentSpec]


class EquipmentFeed(_Strict):
    from_eq: str = Field(alias="from")
    to_eq: str = Field(alias="to")


class PlantRegistry(_Strict):
    plant: str
    units: list[UnitSpec]
    feeds: list[EquipmentFeed] = Field(default_factory=list)


# ---------- failure_modes.yaml ----------

class Direction(StrEnum):
    UP = "up"
    DOWN = "down"
    OSCILLATING = "oscillating"


class SignatureTerm(_Strict):
    tag: str
    direction: Direction
    weight: float = Field(default=1.0, gt=0)


class FailureModeSpec(Draftable):
    id: str
    plant: str
    name: str
    description: str
    generic: str | None = Field(default=None, description="Generic failure mode it specialises, if any")
    severity: Severity = Severity.MEDIUM
    equipment: list[str] = Field(description="Equipment ids it can occur on")
    symptoms: list[str] = Field(default_factory=list)
    typical_causes: list[str] = Field(default_factory=list)
    signature: list[SignatureTerm] = Field(min_length=1)


class FailureModesFile(_Strict):
    failure_modes: list[FailureModeSpec]


# ---------- kpis.yaml ----------

class KpiCategory(StrEnum):
    PRODUCTION = "production"
    EFFICIENCY = "efficiency"
    ENERGY = "energy"
    QUALITY = "quality"
    EMISSIONS = "emissions"


class Better(StrEnum):
    HIGHER = "higher"
    LOWER = "lower"


class KpiSpec(_Strict):
    """A KPI computed from tag values. `expression` is arithmetic (+ - * / **, numbers, parentheses, and the
    functions min, max, abs) over tags written in braces: `{FI-702} * 24`. A bare tag belongs to the KPI's plant;
    `{AMM:FI-401}` names another plant's tag. Evaluated on time-aligned values (e.g. hourly means), then
    aggregated over the reporting period with `aggregate`."""
    id: str
    plant: str = Field(description="Plant the KPI belongs to; bare tags in the expression are this plant's")
    name: str
    description: str | None = None
    category: KpiCategory
    units: str
    expression: str
    aggregate: str = Field(default="mean", pattern="^(mean|sum|min|max)$")
    better: Better = Better.HIGHER
    target: float | None = None


class KpisFile(_Strict):
    kpis: list[KpiSpec]


# ---------- shared/standard (core library) ----------

class EquipmentClass(_Strict):
    code: str
    name: str
    iso14224: str | None = Field(default=None, description="ISO 14224 equipment class code, if one exists")


class GenericFailureMode(_Strict):
    id: str
    name: str
    description: str
    equipment_classes: list[str]
    severity: Severity = Severity.MEDIUM
    symptoms: list[str] = Field(default_factory=list)
