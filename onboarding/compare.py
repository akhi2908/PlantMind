"""Compare a drafted registry with a reviewed one.

    python -m onboarding.compare <draft.yaml> <reference.yaml>

Tag agreement: share of reference tags whose owning equipment (a component counts as its equipment) is the same
in the draft. Class agreement: share of reference equipment, present in the draft under the same id, with the
same class.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from shared.schema.pack import PlantRegistry


def load_registry(path: str | Path) -> PlantRegistry:
    return PlantRegistry(**yaml.safe_load(Path(path).read_text()))


def tag_owners(reg: PlantRegistry) -> dict[str, str]:
    out = {}
    for e in (e for u in reg.units for e in u.equipment):
        out.update({t: e.id for t in e.tags})
        out.update({t: e.id for c in e.components for t in c.tags})
    return out


def classes(reg: PlantRegistry) -> dict[str, str]:
    return {e.id: e.equipment_class for u in reg.units for e in u.equipment}


@dataclass
class Comparison:
    tag_agreement: float
    class_agreement: float
    equipment_found: float
    tag_mismatches: list[tuple[str, str | None, str]] = field(default_factory=list)   # tag, draft, reference
    class_mismatches: list[tuple[str, str, str]] = field(default_factory=list)
    missing_equipment: list[str] = field(default_factory=list)
    extra_equipment: list[str] = field(default_factory=list)


def compare(draft: PlantRegistry, ref: PlantRegistry) -> Comparison:
    d_tags, r_tags = tag_owners(draft), tag_owners(ref)
    d_cls, r_cls = classes(draft), classes(ref)
    tag_mis = [(t, d_tags.get(t), o) for t, o in sorted(r_tags.items()) if d_tags.get(t) != o]
    common = [e for e in r_cls if e in d_cls]
    cls_mis = [(e, d_cls[e], r_cls[e]) for e in common if d_cls[e] != r_cls[e]]
    return Comparison(
        tag_agreement=1 - len(tag_mis) / len(r_tags),
        class_agreement=(1 - len(cls_mis) / len(common)) if common else 0.0,
        equipment_found=len(common) / len(r_cls),
        tag_mismatches=tag_mis, class_mismatches=cls_mis,
        missing_equipment=sorted(set(r_cls) - set(d_cls)), extra_equipment=sorted(set(d_cls) - set(r_cls)))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    c = compare(load_registry(argv[0]), load_registry(argv[1]))
    print(f"tag agreement   {c.tag_agreement:6.1%}")
    print(f"class agreement {c.class_agreement:6.1%}  (equipment found {c.equipment_found:.0%})")
    for t, d, r in c.tag_mismatches:
        print(f"  tag {t}: draft {d}, reference {r}")
    for e, d, r in c.class_mismatches:
        print(f"  class {e}: draft {d}, reference {r}")
    if c.missing_equipment or c.extra_equipment:
        print(f"  missing {c.missing_equipment}; extra {c.extra_equipment}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
