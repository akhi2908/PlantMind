"""Plant pack file formats. A pack is config and data under packs/<name>/:

    pack.yaml                 PackManifest: site, plants (with their simulator run), plant-to-plant feeds
    registry/<PLANT>.yaml     PlantRegistry: units > equipment > components, each with its tags
    failure_modes.yaml        FailureModesFile: process-specific failure modes and detection signatures
    kpis.yaml                 KpisFile: KPIs as expressions over tags (optional)

Tags are written as historian names without the plant prefix (e.g. 'TI-404'); the loader adds the plant
code. Items may carry `sources` and `confidence` (filled by the onboarding agent for review).
"""
from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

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


class PackManifest(_Strict):
    name: str
    title: str
    site: SiteSpec
    plants: list[PlantSpec]
    feeds: list[FeedSpec] = Field(default_factory=list)
    simulator: SimulatorPin | None = None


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
