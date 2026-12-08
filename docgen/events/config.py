"""Settings for event-driven records: `packs/<pack>/docgen/records.yaml` and prompt templates beside it."""
from __future__ import annotations

from datetime import time, timedelta
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

from docgen.config import LlmSettings
from shared.packs import Pack
from shared.schema.pack import Duration


class _S(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ShiftSettings(_S):
    start: time = Field(description="Start of the first shift of the day (plant time, UTC)")
    length: Duration
    names: list[str] = Field(min_length=1)
    crews: list[str] = Field(min_length=1)


class WorkOrderSettings(_S):
    raise_after: Duration
    close_after: Duration
    no_fault_found_shorter_than: Duration
    labour_rate: float
    hours: dict[str, dict[str, float]] = Field(description="{outcome: {priority: hours}}")
    priority_by_criticality: dict[str, str]
    crafts: dict[str, str] = Field(description="{equipment class: craft}, with a `default`")

    def craft(self, equipment_class: str) -> str:
        return self.crafts.get(equipment_class, self.crafts.get("default", "Mechanical"))


class RecordsConfig(_S):
    llm: LlmSettings = LlmSettings()
    shifts: ShiftSettings
    work_orders: WorkOrderSettings
    roles: dict[str, str] = Field(default_factory=dict)


class Records:
    """A pack with its records settings, prompts and output folder."""

    def __init__(self, pack: Pack):
        self.pack = pack
        self.dir = pack.root / "docgen"
        self.config = RecordsConfig(**yaml.safe_load((self.dir / "records.yaml").read_text()))
        dg = yaml.safe_load((self.dir / "docgen.yaml").read_text())
        self.company = dg.get("company", pack.manifest.title)
        self.out = pack.root / "documents"

    def prompt(self, name: str) -> str:
        return (self.dir / "prompts" / f"{name}.md").read_text()

    def plant_name(self, code: str) -> str:
        return next((p.name for p in self.pack.manifest.plants if p.code == code), f"Plant {code}")

    def raw_path(self, plant: str, key: str) -> Path:
        return self.out / plant / "records" / "raw" / f"{key}.md"

    @property
    def shift_length(self) -> timedelta:
        return self.config.shifts.length
