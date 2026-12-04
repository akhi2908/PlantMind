"""Onboarding agent, without LLM calls: assembly, the validator feedback loop, inputs, and the saved AMM draft."""
from pathlib import Path

import pytest

from onboarding.agent import (DraftFailed, DraftOutput, TagAssignment, assemble, draft, missing_provenance,
                             output_schema)
from onboarding.compare import compare, load_registry, tag_owners
from onboarding.draft import registry_yaml, review_md
from onboarding.inputs import OnboardingInputs, default_documents, gather, render
from shared.packs import load_pack
from shared.schema.nodes import TagRole
from shared.schema.timeseries import TagSpec
from simulator_service.adapters.base import RegistrySeed

from .conftest import PACK, ROOT

SAVED_AMM_DRAFT = ROOT / "onboarding" / "samples" / "AMM.draft.yaml"


def _reference_output(plant="AMM") -> DraftOutput:
    """The hand-curated registry turned into what the model would return."""
    ref = load_pack(PACK).registries[plant]
    owners = {}
    for e in (e for u in ref.units for e in u.equipment):
        owners.update({t: e.id for t in e.tags})
        owners.update({t: f"{e.id}/{c.id}" for c in e.components for t in c.tags})
    reg = ref.model_copy(deep=True)
    for u in reg.units:
        u.sources, u.confidence = ["doc:test"], 0.8
        for e in u.equipment:
            e.tags, e.sources, e.confidence = [], ["seed:" + e.id], 0.9
            for c in e.components:
                c.tags, c.sources, c.confidence = [], ["doc:test"], 0.5
    return DraftOutput(registry=reg, review=[],
                       tag_assignments=[TagAssignment(tag=t, owner=o, confidence=0.9, sources=["seed"])
                                        for t, o in owners.items()])


def _inputs(out: DraftOutput) -> OnboardingInputs:
    tags = [TagSpec(tag=a.tag, description="x", units="-", role=TagRole.IND) for a in out.tag_assignments]
    return OnboardingInputs(plant="AMM", plant_name="test", tags=tags, seed=RegistrySeed())


def test_feedback_loop_fixes_errors():
    good = _reference_output()
    bad = good.model_copy(deep=True)
    bad.tag_assignments = bad.tag_assignments[1:] + [TagAssignment(tag="XX-1", owner="NOPE", confidence=0.2,
                                                                   sources=[])]
    seen = []

    def call(system, messages):
        seen.append(messages)
        out = bad if len(seen) == 1 else good
        return out, out.model_dump_json(), 0.1

    res = draft(load_pack(PACK), _inputs(good), call)
    assert res.attempts == 2 and res.report.ok and abs(res.usd - 0.2) < 1e-9
    retry = seen[1][0]["content"][-1]["text"]
    assert "not assigned to any equipment" in retry and "owner NOPE" in retry
    assert seen[1][0]["content"][0] == seen[0][0]["content"][0]          # cached prefix unchanged
    assert compare(res.registry, load_pack(PACK).registries["AMM"]).tag_agreement == 1.0
    text = registry_yaml(res, "DRAFT")
    assert text.startswith("# DRAFT") and "class:" in text
    assert "| " in review_md(res, "AMM")


def test_schema_requires_provenance_and_loop_checks_it():
    schema = output_schema()
    eq = schema["$defs"]["EquipmentSpec"]
    assert {"sources", "confidence"} <= set(eq["required"]) and "minimum" not in str(schema)
    out = _reference_output()
    out.registry.units[0].equipment[0].sources = []
    reg, _ = assemble(out)
    assert missing_provenance(reg) == [f"equipment {out.registry.units[0].equipment[0].id} has no sources or no "
                                       "confidence"]


def test_gives_up_after_max_attempts():
    good = _reference_output()
    bad = good.model_copy(deep=True)
    bad.tag_assignments = bad.tag_assignments[1:]
    with pytest.raises(DraftFailed):
        draft(load_pack(PACK), _inputs(good), lambda s, m: (bad, "{}", 0.0), max_attempts=2)


def test_inputs_never_include_answer_keys(amm_run, tmp_path):
    docs = default_documents(amm_run)
    assert docs and all(d.parent == amm_run and d.suffix == ".md" for d in docs)
    with pytest.raises(ValueError):
        gather(load_pack(PACK), "AMM", documents=[amm_run / "key" / "notes.md"])
    inp = gather(load_pack(PACK), "AMM")
    text = render(inp)
    assert len(inp.tags) > 0 and all(t.tag in text for t in inp.tags)


def test_saved_amm_draft_agrees_with_curated_registry():
    """The onboarding agent's AMM draft (saved from a real run) against the hand-curated registry."""
    if not SAVED_AMM_DRAFT.exists():
        pytest.skip("no saved AMM draft")
    d, ref = load_registry(SAVED_AMM_DRAFT), load_pack(PACK).registries["AMM"]
    c = compare(d, ref)
    assert c.tag_agreement >= 0.85, c.tag_mismatches
    assert c.class_agreement >= 0.85, c.class_mismatches
    assert set(tag_owners(d)) == set(tag_owners(ref))
