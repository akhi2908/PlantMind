"""Shared contract #4: the simulator adapter interface.

An adapter turns one simulator's output into PlantMind's models. It reads only what an agent may see:
the historian and the tag dictionary. It must never open answer keys or scenario files.

One adapter "plant" is one simulator unit (e.g. one ProcessSimulator `Unit`); the plant code (the
site-historian prefix) is assigned by the pack, not by the adapter.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import pandas as pd

from shared.schema.timeseries import TagSpec


@dataclass
class RunData:
    """A recorded run. `points` is long format: tag (unprefixed), timestamp (UTC), value, quality."""
    source: str
    tags: list[TagSpec]
    points: pd.DataFrame
    start: datetime
    end: datetime


@dataclass
class SeedEquipment:
    id: str
    label: str
    x: float | None = None
    y: float | None = None


@dataclass
class SeedTag:
    tag: str
    x: float | None = None
    y: float | None = None
    near_equipment: str | None = None   # adapter's best guess from layout


@dataclass
class RegistrySeed:
    """Structured starting point for the onboarding agent: what the simulator knows about equipment."""
    equipment: list[SeedEquipment] = field(default_factory=list)
    tags: list[SeedTag] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


class SimulatorAdapter(ABC):
    name: str

    @abstractmethod
    def open_run(self, run_dir: Path) -> RunData:
        """Read a recorded run. Never reads answer keys."""

    @abstractmethod
    def registry_seed(self, run_dir: Path, unit_dir: Path | None = None) -> RegistrySeed:
        """Best-effort equipment and tag layout, used only as input to onboarding."""
