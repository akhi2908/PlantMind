"""Build the batch request of each LLM job from the pack's prompt templates. The system prompt (rules plus the
plant context) is identical for every job of a plant, so it is cached; the per-document request comes after it."""
from __future__ import annotations

import re

from shared.packs import equipment_classes

from docgen.catalog import LlmJob
from docgen.context import PlantFacts


def _clean_description(text: str, drop_sections: list[str]) -> str:
    """Drop the generator banner and the configured sections of the process description; documents describe the
    plant, not a model of it."""
    out, skipping = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            skipping = line[3:].strip() in drop_sections
        if not skipping and not line.startswith("_Generated"):
            out.append(line)
    return "\n".join(out)


def system_blocks(f: PlantFacts) -> list[dict]:
    dg = f.dg
    ctx = f.context_markdown().replace(f.process_description, _clean_description(f.process_description, dg.config.plants[f.plant].drop_sections)) \
        if f.process_description else f.context_markdown()
    text = dg.prompt("system").format(company=dg.config.company, plant_context=ctx)
    return [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]


def user_prompt(f: PlantFacts, job: LlmJob) -> str:
    if job.kind == "manual":
        c = equipment_classes()[job.subject]
        return f.dg.prompt("manual").format(
            class_name=c.name, class_code=c.code, iso_code=c.iso14224 or "-", plant_name=f.plant_name,
            equipment_list="\n".join(f.equipment_block(e) for e in f.equipment_of_class(job.subject)),
            failure_modes=f.failure_modes_for(job.subject))
    if job.kind == "sop":
        unit = next(u for u in f.registry.units if u.id == job.subject)
        ids = {e.id for e in unit.equipment}
        conn = [f"{x.from_eq} -> {x.to_eq}" for x in f.registry.feeds if (x.from_eq in ids) != (x.to_eq in ids)]
        eq_text = []
        for e in unit.equipment:
            eq_text.append(f.equipment_block(e, with_tags=False))
            tags = f.all_tags_of(e)
            if tags:
                eq_text += ["", "| Tag | Description | Role | Instrument range | Commissioning baseline | On |",
                            "|---|---|---|---|---|---|"] + [f.tag_line(t, owner) for owner, t in tags] + [""]
        return f.dg.prompt("sop").format(unit_name=unit.name, unit_function=unit.function or "", plant_name=f.plant_name,
                                         unit_equipment="\n".join(eq_text), connections="; ".join(conn) or "none")
    raise ValueError(f"unknown job kind {job.kind}")


TAG_LIKE = re.compile(r"(?<![A-Za-z0-9-])([A-Z]{1,4}-\d{2,4}(?:\.[A-Z]{2,4})?)(?![A-Za-z0-9-])")


def unknown_identifiers(text: str, known: set[str]) -> list[str]:
    """Tag- or equipment-like tokens in generated text that the plant does not have (loop names count as known)."""
    return sorted({m for m in TAG_LIKE.findall(text) if m not in known and m.split(".")[0] not in known})
