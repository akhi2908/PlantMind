"""Docgen settings of a pack: `packs/<pack>/docgen/docgen.yaml` plus the prompt templates beside it."""
from __future__ import annotations

import os
from datetime import date
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from shared.packs import Pack


class _S(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PlantDocgen(_S):
    process_description: str | None = None
    unit_dir_env: str | None = None
    baseline_hours: float = 24
    drawing_number: str


class LlmSettings(_S):
    model: str = "claude-opus-5-5"
    effort: str = "medium"
    max_tokens: int = 16000


class Interval(_S):
    task: str
    interval: str


class DocMeta(_S):
    revision: str = "A"
    doc_date: date
    author: str


class ManualSpec(_S):
    revision: str | None = None
    doc_date: date | None = None
    author: str | None = None
    intervals: list[Interval] = Field(default_factory=list)


class Superseded(_S):
    equipment_class: str = Field(alias="class")
    revision: str
    doc_date: date
    author: str
    change_note: str
    interval_overrides: dict[str, str] = Field(default_factory=dict)


class DocgenConfig(_S):
    company: str
    document_owner: str
    plants: dict[str, PlantDocgen]
    llm: LlmSettings = LlmSettings()
    manual_defaults: DocMeta
    manuals: dict[str, ManualSpec] = Field(default_factory=dict)
    superseded: list[Superseded] = Field(default_factory=list)
    sop_defaults: DocMeta
    business: dict[str, Any] = Field(default_factory=dict)

    def manual_meta(self, equipment_class: str) -> DocMeta:
        m = self.manuals.get(equipment_class, ManualSpec())
        d = self.manual_defaults
        return DocMeta(revision=m.revision or d.revision, doc_date=m.doc_date or d.doc_date,
                       author=m.author or d.author)


class Docgen:
    """A pack with its docgen settings and output folder."""

    def __init__(self, pack: Pack):
        self.pack = pack
        self.dir = pack.root / "docgen"
        self.config = DocgenConfig(**yaml.safe_load((self.dir / "docgen.yaml").read_text()))
        self.out = pack.root / "documents"

    def prompt(self, name: str) -> str:
        return (self.dir / "prompts" / f"{name}.md").read_text()

    def unit_dir(self, plant: str) -> Path:
        """Simulator unit folder holding the HMI layout; default two levels above the run folder."""
        spec = self.config.plants[plant]
        if spec.unit_dir_env and os.environ.get(spec.unit_dir_env):
            return Path(os.environ[spec.unit_dir_env])
        return self.pack.run_dir(plant).resolve().parents[1]
