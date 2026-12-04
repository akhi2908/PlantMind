"""What the onboarding agent may read about a plant: the adapter's registry seed, the tag dictionary (through the
adapter) and the plant's documents. Never simulator source, answer keys or scenario files.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from shared.packs import Pack, equipment_classes
from shared.schema.timeseries import TagSpec
from simulator_service.adapters.base import RegistrySeed
from simulator_service.adapters.plantsim import ADAPTERS


@dataclass
class OnboardingInputs:
    plant: str
    plant_name: str
    tags: list[TagSpec]
    seed: RegistrySeed
    documents: dict[str, str] = field(default_factory=dict)   # name -> text


def default_unit_dir(run_dir: Path) -> Path:
    """The simulator unit folder that holds a run's HMI layout: `<unit>/runs/<run>` -> `<unit>`."""
    return run_dir.resolve().parent.parent


def default_documents(run_dir: Path) -> list[Path]:
    """Documents that ship with a run: top-level Markdown files only (never subfolders such as key/)."""
    return sorted(p for p in run_dir.glob("*.md") if p.is_file())


def gather(pack: Pack, plant: str, unit_dir: Path | None = None,
           documents: list[Path] | None = None) -> OnboardingInputs:
    spec = next(p for p in pack.manifest.plants if p.code == plant)
    adapter = ADAPTERS[spec.adapter]
    run_dir = pack.run_dir(plant)
    unit_dir = unit_dir or default_unit_dir(run_dir)
    docs = documents if documents is not None else default_documents(run_dir)
    for d in docs:
        if "key" in Path(d).resolve().parts:
            raise ValueError(f"refusing to read {d}: answer-key folders are off limits")
    return OnboardingInputs(plant=plant, plant_name=spec.name, tags=adapter.open_run_tags(run_dir),
                            seed=adapter.registry_seed(run_dir, unit_dir),
                            documents={Path(d).name: Path(d).read_text() for d in docs})


def render(inp: OnboardingInputs) -> str:
    """The plant-specific part of the prompt, as plain text."""
    lines = [f"# Plant {inp.plant}: {inp.plant_name}", "", "## Tag dictionary (tag | role | units | description)"]
    lines += [f"{t.tag} | {t.role.value} | {t.units} | {t.description}" for t in inp.tags]
    lines += ["", "## Registry seed: equipment found on the HMI drawing (id | label | x, y)"]
    if inp.seed.equipment:
        lines += [f"{e.id} | {e.label} | {e.x:.0f}, {e.y:.0f}" if e.x is not None else f"{e.id} | {e.label} | -"
                  for e in inp.seed.equipment]
    else:
        lines.append("(none found)")
    lines += ["", "## Registry seed: tag positions on the HMI drawing (tag | x, y | nearest equipment, a guess)"]
    lines += [f"{t.tag} | " + (f"{t.x:.0f}, {t.y:.0f}" if t.x is not None else "-") + f" | {t.near_equipment or '-'}"
              for t in inp.seed.tags]
    lines += ["", "Seed notes: " + "; ".join(inp.seed.notes or ["none"])]
    lines += ["", "## Equipment classes you may use (code | name)"]
    lines += [f"{c.code} | {c.name}" for c in equipment_classes().values()]
    for name, text in inp.documents.items():
        lines += ["", f"## Document: {name}", "", text]
    return "\n".join(lines)
