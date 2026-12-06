"""Plant facts every document of a plant is written from: registry, tag dictionary, commissioning baseline and the
simulator's agent-facing process description. Read from the pack and the run folder only (never `key/`)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta
from functools import cached_property

import pandas as pd

from shared.packs import equipment_classes, generic_failure_modes
from shared.schema.pack import EquipmentSpec, PlantRegistry, UnitSpec
from shared.schema.timeseries import TagSpec
from simulator_service.adapters.plantsim import ADAPTERS

from docgen.config import Docgen


def fmt(v: float | None) -> str:
    if v is None or pd.isna(v):
        return "-"
    a = abs(v)
    return f"{v:,.0f}" if a >= 1000 else f"{v:.1f}" if a >= 10 else f"{v:.2f}"


@dataclass
class Baseline:
    median: float
    p05: float
    p95: float

    def text(self, units: str) -> str:
        if self.p95 - self.p05 < 1e-9:
            return f"{fmt(self.median)} {units}".strip()
        return f"{fmt(self.median)} {units} (normal band {fmt(self.p05)} to {fmt(self.p95)})".strip()


def compute_baseline(points: pd.DataFrame, hours: float) -> dict[str, Baseline]:
    """Median and 5-95 % band of good-quality values over the first `hours` of a run, per tag."""
    t0 = points["timestamp"].min()
    w = points[(points["timestamp"] < t0 + timedelta(hours=hours)) & (points["quality"] == 0)]
    q = w.groupby("tag")["value"].quantile([0.05, 0.5, 0.95]).unstack()
    return {tag: Baseline(r[0.5], r[0.05], r[0.95]) for tag, r in q.iterrows()}


@dataclass
class PlantFacts:
    dg: Docgen
    plant: str
    tags: dict[str, TagSpec] = field(default_factory=dict)
    baseline: dict[str, Baseline] = field(default_factory=dict)
    process_description: str = ""

    @classmethod
    def load(cls, dg: Docgen, plant: str) -> "PlantFacts":
        spec = next(p for p in dg.pack.manifest.plants if p.code == plant)
        run_dir = dg.pack.run_dir(plant)
        run = ADAPTERS[spec.adapter].open_run(run_dir)
        cfg = dg.config.plants[plant]
        desc = ""
        if cfg.process_description and (run_dir / cfg.process_description).exists():
            desc = (run_dir / cfg.process_description).read_text()
        return cls(dg, plant, {t.tag: t for t in run.tags}, compute_baseline(run.points, cfg.baseline_hours), desc)

    @property
    def registry(self) -> PlantRegistry:
        return self.dg.pack.registries[self.plant]

    @property
    def plant_name(self) -> str:
        return next(p.name for p in self.dg.pack.manifest.plants if p.code == self.plant)

    @cached_property
    def equipment(self) -> dict[str, tuple[UnitSpec, EquipmentSpec]]:
        return {e.id: (u, e) for u in self.registry.units for e in u.equipment}

    def classes_in_use(self) -> list[str]:
        seen: list[str] = []
        for _, e in self.equipment.values():
            if e.equipment_class not in seen:
                seen.append(e.equipment_class)
        return seen

    def equipment_of_class(self, cls: str) -> list[EquipmentSpec]:
        return [e for _, e in self.equipment.values() if e.equipment_class == cls]

    def all_tags_of(self, eq: EquipmentSpec) -> list[tuple[str, str]]:
        """(owner label, tag) for the equipment and its components."""
        out = [(eq.id, t) for t in eq.tags]
        for c in eq.components:
            out += [(f"{eq.id} {c.name.lower()}", t) for t in c.tags]
        return out

    def tag_line(self, tag: str, owner: str | None = None) -> str:
        s = self.tags[tag]
        rng = f"{fmt(s.range_lo)} to {fmt(s.range_hi)} {s.units}" if s.range_lo is not None else "-"
        base = self.baseline.get(tag)
        b = base.text(s.units) if base and s.role.value in ("PV", "IND", "SP") else "-"
        o = f" | {owner}" if owner else ""
        return f"| `{tag}` | {s.description} | {s.role.value} | {rng} | {b}{o} |"

    def equipment_block(self, eq: EquipmentSpec, with_tags: bool = True) -> str:
        cls = equipment_classes()[eq.equipment_class].name
        lines = [f"- **{eq.id}** {eq.name} ({cls}, criticality {eq.criticality.value})"]
        if eq.components:
            lines.append("  - Components: " + ", ".join(c.name for c in eq.components))
        if with_tags:
            tags = self.all_tags_of(eq)
            if tags:
                lines.append("  - Tags: " + ", ".join(f"`{t}`" for _, t in tags))
        return "\n".join(lines)

    def failure_modes_for(self, cls: str) -> str:
        out = []
        for g in generic_failure_modes().values():
            if cls in g.equipment_classes:
                out.append(f"- {g.name} (generic): {g.description}. Symptoms: {', '.join(g.symptoms)}.")
        eq_ids = {e.id for e in self.equipment_of_class(cls)}
        for fm in self.dg.pack.failure_modes.failure_modes:
            if fm.plant == self.plant and eq_ids & set(fm.equipment):
                sig = ", ".join(f"`{t.tag}` {t.direction.value}" for t in fm.signature)
                out.append(f"- {fm.name} (on {', '.join(fm.equipment)}): {fm.description.strip()} "
                           f"Symptoms: {', '.join(fm.symptoms)}. Typical causes: {', '.join(fm.typical_causes)}. "
                           f"Tag signature: {sig}.")
        return "\n".join(out) or "- (none listed; use common failure modes for this class)"

    def context_markdown(self) -> str:
        """The shared, cacheable part of every prompt for this plant."""
        parts = [f"## Plant: {self.plant_name} (plant code {self.plant})", ""]
        parts += ["## Asset register", ""]
        for u in self.registry.units:
            parts.append(f"### Unit {u.id}: {u.name}" + (f". {u.function}" if u.function else ""))
            parts += [self.equipment_block(e) for e in u.equipment]
            parts.append("")
        site_feeds = [x for x in self.dg.pack.manifest.feeds if self.plant in (x.from_plant, x.to_plant)]
        if site_feeds:
            parts += ["Links to other plants on the site: " + "; ".join(
                f"{x.from_plant} -> {x.to_plant}: {x.what}" for x in site_feeds), ""]
        if self.registry.feeds:
            parts += ["Process flow between equipment: "
                      + "; ".join(f"{f.from_eq} -> {f.to_eq}" for f in self.registry.feeds), ""]
        parts += ["## Tag dictionary and commissioning baseline",
                  "Baseline = median and 5-95 % band of good values during the first day of steady operation.", "",
                  "| Tag | Description | Role | Instrument range | Commissioning baseline |", "|---|---|---|---|---|"]
        parts += [self.tag_line(t) for t in self.tags]
        if self.process_description:
            parts += ["", "## Process description (from the process design package)", "", self.process_description]
        return "\n".join(parts)
