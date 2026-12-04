"""Which documents a plant gets, with their ids, titles, files and the assets they describe.

- one equipment manual per equipment class in the registry, plus any superseded revisions from the pack config
- one SOP per unit
- one P&ID per plant
LLM jobs (manual and SOP bodies) are listed by `llm_jobs`.
"""
from __future__ import annotations

from dataclasses import dataclass

from knowledge.ingest.manifest import DocEntry
from shared.packs import equipment_classes
from shared.schema import NodeType, make_id
from shared.schema.nodes import DocStatus

from docgen.context import PlantFacts


def code_of(s: str) -> str:
    """'heat_exchanger' -> 'HEAT-EXCHANGER' (document numbers allow no underscores)."""
    return s.upper().replace("_", "-")


def doc_id(plant: str | None, number: str, revision: str) -> str:
    return make_id(NodeType.DOCUMENT, f"{number}@{revision}", plant)


@dataclass
class LlmJob:
    custom_id: str          # batch request id; also the raw body's file stem
    kind: str               # manual | sop
    subject: str            # equipment class code or unit id
    plant: str

    @property
    def raw_file(self) -> str:
        return f"{self.plant}/raw/{self.custom_id}.md"


def manual_number(cls: str) -> str:
    return f"MAN-{code_of(cls)}"


def sop_number(unit_id: str) -> str:
    return f"SOP-{code_of(unit_id)}"


def llm_jobs(f: PlantFacts) -> list[LlmJob]:
    jobs = [LlmJob(f"{f.plant}-{manual_number(c)}", "manual", c, f.plant) for c in f.classes_in_use()]
    jobs += [LlmJob(f"{f.plant}-{sop_number(u.id)}", "sop", u.id, f.plant) for u in f.registry.units]
    return jobs


def manual_entries(f: PlantFacts) -> list[DocEntry]:
    out = []
    cfg = f.dg.config
    for c in f.classes_in_use():
        meta = cfg.manual_meta(c)
        num = manual_number(c)
        name = equipment_classes()[c].name
        describes = [make_id(NodeType.EQUIPMENT, e.id, f.plant) for e in f.equipment_of_class(c)]
        title = f"{name} operation and maintenance manual, {f.plant_name}"
        older = [s for s in cfg.superseded if s.equipment_class == c]
        cur = doc_id(f.plant, num, meta.revision)
        out.append(DocEntry(id=cur, doc_type="manual", title=title, revision=meta.revision, doc_date=meta.doc_date,
                            author=meta.author, file=f"{f.plant}/manuals/{num}@{meta.revision}.md",
                            describes=describes,
                            supersedes=doc_id(f.plant, num, older[-1].revision) if older else None))
        for i, s in enumerate(older):
            out.append(DocEntry(id=doc_id(f.plant, num, s.revision), doc_type="manual", title=title,
                                revision=s.revision, doc_date=s.doc_date, author=s.author,
                                status=DocStatus.SUPERSEDED, file=f"{f.plant}/manuals/{num}@{s.revision}.md",
                                describes=describes,
                                supersedes=doc_id(f.plant, num, older[i - 1].revision) if i else None))
    return out


def sop_entries(f: PlantFacts) -> list[DocEntry]:
    meta = f.dg.config.sop_defaults
    out = []
    for u in f.registry.units:
        num = sop_number(u.id)
        out.append(DocEntry(id=doc_id(f.plant, num, meta.revision), doc_type="sop",
                            title=f"Standard operating procedure: {u.name}, {f.plant_name}", revision=meta.revision,
                            doc_date=meta.doc_date, author=meta.author,
                            file=f"{f.plant}/sops/{num}@{meta.revision}.md",
                            describes=[make_id(NodeType.UNIT, u.id, f.plant)]
                            + [make_id(NodeType.EQUIPMENT, e.id, f.plant) for e in u.equipment]))
    return out
