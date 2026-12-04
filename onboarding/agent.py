"""The onboarding agent: drafts a plant registry from the inputs in `onboarding.inputs`, for human review.

One structured-output call to Claude returns the asset hierarchy (registry schema, tag lists left empty) and one
assignment per tag with its sources and confidence. The registry is assembled from those, checked with the pack
validator, and validator errors are sent back for a corrected draft. Nothing is written to the graph.
"""
from __future__ import annotations

import copy
from collections.abc import Callable
from dataclasses import dataclass, field

from pydantic import BaseModel, ConfigDict, Field

from shared.packs import Pack, ValidationReport, validate_pack
from shared.schema.pack import FailureModesFile, KpisFile, PlantRegistry

from onboarding.inputs import OnboardingInputs, render

MODEL = "claude-opus-5-5"
MAX_ATTEMPTS = 3
EST_USD_PER_CALL = 1.0          # checked against the budget before each call

SYSTEM = """You are an asset-onboarding engineer. From a plant's tag dictionary, a structured seed taken from its \
HMI drawing, and its process documents, you draft the plant's asset registry: units (functional groupings), \
equipment, components, and the owner of every tag. A human engineer reviews your draft before anything is used, \
so be explicit about what you are unsure of.

Rules for the registry:
1. Equipment ids: use the equipment numbers from the seed whenever the seed has them. Seed rows labelled \
"control valve driven by <loop>" are control valves. If the documents or the seed notes clearly describe \
equipment that has no number (or that the seed lacks) and that you need, propose an id that follows the plant's numbering, give it confidence 0.5 or lower and say so \
in the review list. Do not invent equipment no source supports.
2. Equipment class: one code from the class list. Criticality: high for main rotating machines and the main \
process vessels and reactors, medium otherwise, low for minor items.
3. Units group equipment by process function, in flow order, with short lower-case ids (letters and underscores) \
and a one-sentence function.
4. Components only where they help: catalyst beds or sections that have their own measurements, and the usual \
maintainable parts of rotating machines (type `bearing`, `seal`, ...). Component ids are short and lower-case.
5. Tag ownership (every tag in the dictionary exactly once, no others):
   - a temperature, pressure, level, speed, vibration or analyser measurement belongs to the equipment (or \
component) where it is measured;
   - the PV of a flow loop, and every SP, OP and MODE tag of any loop, and every valve position tag, belong to \
the loop's final control element (its control valve); a loop that drives a machine rather than a valve (e.g. a \
speed or capacity controller) belongs to that machine;
   - the PV of a temperature, pressure, level or analyser loop belongs where it is measured, like an indicator;
   - an indicator flow belongs to the equipment whose throughput it measures (usually the one it leaves).
   Write the owner as `<equipment id>` or `<equipment id>/<component id>`.
6. Leave every `tags` list in the registry empty; tag ownership goes only in `tag_assignments`.
7. Feeds: the main process connections between equipment (from -> to), following the documents' flowsheet.
8. Every unit, equipment item and component carries `sources` and a `confidence` (0 to 1). Sources are short \
strings: `seed:<id>` for a seed row, `tags:<tag>` for a tag description, `doc:<document>#<section heading>` for \
a document passage. Confidence 0.9 or more only when two sources agree.
9. `review` lists the items a reviewer should check first (confidence below 0.7, invented ids, guesses about \
ownership), each with the reason.

Be process-literate but do not assume anything the sources do not support."""


class TagAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tag: str
    owner: str = Field(description="<equipment id> or <equipment id>/<component id>")
    confidence: float
    sources: list[str]


class ReviewItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item: str = Field(description="e.g. 'equipment E-201', 'tag TI-202', 'unit synthesis'")
    proposal: str
    confidence: float
    reason: str


class DraftOutput(BaseModel):
    """What the model returns."""
    model_config = ConfigDict(extra="forbid")
    registry: PlantRegistry
    tag_assignments: list[TagAssignment]
    review: list[ReviewItem]


@dataclass
class DraftResult:
    registry: PlantRegistry
    assignments: list[TagAssignment]
    review: list[ReviewItem]
    report: ValidationReport
    attempts: int
    usd: float = 0.0
    errors_by_attempt: list[list[str]] = field(default_factory=list)


def output_schema() -> dict:
    """JSON schema sent to the model: DraftOutput, with `sources` and `confidence` required on every registry item
    (they are optional in the pack format, which also holds reviewed registries). Numeric bounds and defaults are
    dropped (not supported by structured outputs); the response is validated against DraftOutput afterwards."""
    schema = DraftOutput.model_json_schema()

    def clean(node):
        if isinstance(node, dict):
            for k in ("minimum", "maximum", "default", "title"):
                node.pop(k, None)
            for v in node.values():
                clean(v)
        elif isinstance(node, list):
            for v in node:
                clean(v)

    clean(schema)
    for d in schema.get("$defs", {}).values():
        props = d.get("properties", {})
        if "sources" in props and "confidence" in props:
            props["confidence"] = {"type": "number", "description": "0 to 1"}
            d["required"] = sorted(set(d.get("required", [])) | {"sources", "confidence"})
    return schema


def missing_provenance(reg: PlantRegistry) -> list[str]:
    errors = []
    for u in reg.units:
        items = [(f"unit {u.id}", u)] + [(f"equipment {e.id}", e) for e in u.equipment] + \
            [(f"component {e.id}/{c.id}", c) for e in u.equipment for c in e.components]
        errors += [f"{name} has no sources or no confidence" for name, it in items
                   if not it.sources or it.confidence is None]
    return errors


def assemble(out: DraftOutput) -> tuple[PlantRegistry, list[str]]:
    """Put each tag on its owner. Returns the registry and any assignment errors."""
    reg = copy.deepcopy(out.registry)
    owners: dict[str, list[str]] = {}
    for eq in (e for u in reg.units for e in u.equipment):
        eq.tags = []
        owners[eq.id] = eq.tags
        for c in eq.components:
            c.tags = []
            owners[f"{eq.id}/{c.id}"] = c.tags
    errors = []
    for a in out.tag_assignments:
        if a.owner not in owners:
            errors.append(f"tag {a.tag}: owner {a.owner} is not an equipment id or <equipment>/<component> id")
        elif a.tag in owners[a.owner]:
            errors.append(f"tag {a.tag} is assigned to {a.owner} twice")
        else:
            owners[a.owner].append(a.tag)
    return reg, errors


def check(pack: Pack, plant: str, reg: PlantRegistry, sim_tags: set[str]) -> ValidationReport:
    """Validate one plant's registry on its own (other plants, feeds, failure modes and KPIs left out)."""
    manifest = pack.manifest.model_copy(update={
        "plants": [p for p in pack.manifest.plants if p.code == plant], "feeds": []})
    solo = Pack(pack.root, manifest, {plant: reg}, FailureModesFile(failure_modes=[]), KpisFile(kpis=[]))
    return validate_pack(solo, {plant: sim_tags})


# (system, messages) -> (DraftOutput or None, raw text, usd). Swapped out in tests.
Caller = Callable[[str, list[dict]], tuple[DraftOutput | None, str, float]]


def claude_caller(budget, effort: str = "high") -> Caller:
    import anthropic

    client = anthropic.Anthropic()

    def call(system: str, messages: list[dict]) -> tuple[DraftOutput | None, str, float]:
        budget.check(EST_USD_PER_CALL)
        with client.messages.stream(
            model=MODEL, max_tokens=64000,
            system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            messages=messages, thinking={"type": "adaptive"},
            output_config={"effort": effort, "format": {"type": "json_schema", "schema": output_schema()}},
        ) as stream:
            msg = stream.get_final_message()
        usd = budget.charge(msg.model, msg.usage, note=f"onboarding draft ({msg.stop_reason})")
        text = "".join(b.text for b in msg.content if b.type == "text")
        if msg.stop_reason == "refusal":
            raise RuntimeError(f"model declined: {msg.stop_details}")
        if msg.stop_reason == "max_tokens":
            return None, text, usd
        return DraftOutput.model_validate_json(text), text, usd

    return call


def _request(inp: OnboardingInputs, previous: str | None, errors: list[str]) -> list[dict]:
    """One user turn. Retries start a fresh conversation (the plant inputs first, so they stay cached) holding the
    rejected draft and the validator's errors, rather than replaying the earlier turn."""
    content = [{"type": "text", "text": render(inp), "cache_control": {"type": "ephemeral"}}]
    if previous is None:
        content.append({"type": "text", "text": f"Draft the registry for plant {inp.plant}."})
    else:
        content.append({"type": "text", "text": f"Your earlier draft for plant {inp.plant}:\n\n{previous}\n\n"
                        "The validator rejected it:\n- " + "\n- ".join(errors)
                        + "\n\nReturn the full corrected draft."})
    return [{"role": "user", "content": content}]


def draft(pack: Pack, inp: OnboardingInputs, call: Caller, max_attempts: int = MAX_ATTEMPTS) -> DraftResult:
    sim_tags = {t.tag for t in inp.tags}
    usd, history, previous, errors = 0.0, [], None, []
    for attempt in range(1, max_attempts + 1):
        out, raw, cost = call(SYSTEM, _request(inp, previous, errors))
        usd += cost
        if out is None:
            reg, report = None, ValidationReport(errors=["the output was cut off; keep sources and reasons short"])
        else:
            out.registry.plant = inp.plant
            reg, errors = assemble(out)
            report = check(pack, inp.plant, reg, sim_tags)
            report.errors[:0] = errors + missing_provenance(reg)
        history.append(list(report.errors))
        if report.ok:
            return DraftResult(reg, out.tag_assignments, out.review, report, attempt, usd, history)
        previous, errors = (raw if out is not None else previous), report.errors
    raise DraftFailed(history, usd)


class DraftFailed(RuntimeError):
    def __init__(self, history: list[list[str]], usd: float):
        super().__init__(f"draft still invalid after {len(history)} attempts (${usd:.2f}): {history[-1][:10]}")
        self.history, self.usd = history, usd
