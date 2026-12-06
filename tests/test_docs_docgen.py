"""Docgen without LLM calls: assembly of controlled documents, checks on generated text, business data, and the
committed document set covering every equipment class and unit of the pack."""
from datetime import date
from pathlib import Path

import pytest

from docgen.config import Docgen, DocgenConfig
from docgen.manuals.assemble import MARKER, assemble_manual
from docgen.manuals.batch import BUDGET, estimate_usd
from docgen.manuals.prompts import unknown_identifiers
from knowledge.ingest.manifest import DocEntry, load_index
from shared.packs import load_pack
from shared.schema.nodes import DocStatus

from .conftest import PACK

DG = Docgen(load_pack(PACK))


def test_unknown_identifiers_flags_invented_tags():
    known = {"TI-100", "FIC-100", "FIC-100.PV", "P-101"}
    text = "Watch `TI-100`, `FIC-100.SP` (loop known), P-101 and VI-999. Not TI-1000x."
    assert unknown_identifiers(text, known) == ["VI-999"]


def test_superseded_manual_differs_only_where_configured():
    cfg = DocgenConfig(**{
        "company": "C", "document_owner": "O", "plants": {},
        "manual_defaults": {"doc_date": "2024-01-01", "author": "a"},
        "sop_defaults": {"doc_date": "2024-01-01", "author": "a"},
        "manuals": {"pump": {"revision": "B", "intervals": [{"task": "Bearing check", "interval": "1 y"},
                                                             {"task": "Seal check", "interval": "2 y"}]}},
        "superseded": [{"class": "pump", "revision": "A", "doc_date": "2020-01-01", "author": "a",
                        "change_note": "Bearing check now yearly", "interval_overrides": {"Bearing check": "3 y"}}]})
    mk = lambda rev, d, st: DocEntry(id=f"doc:MAN-PUMP@{rev}", doc_type="manual", title="Pump", revision=rev,
                                     doc_date=d, author="a", status=st, file=f"MAN-PUMP@{rev}.md", describes=[])
    b, a = mk("B", date(2024, 1, 1), DocStatus.CURRENT), mk("A", date(2020, 1, 1), DocStatus.SUPERSEDED)
    out = assemble_manual(f"## 4. Maintenance\n### 4.1 Intervals\n{MARKER}\n\nText.", b, [b, a], cfg, "XP", "pump")
    assert "| Bearing check | 1 y |" in out["MAN-PUMP@B.md"] and "| Bearing check | 3 y |" in out["MAN-PUMP@A.md"]
    assert "| Seal check | 2 y |" in out["MAN-PUMP@A.md"]
    assert "Bearing check now yearly" in out["MAN-PUMP@B.md"] and "Bearing check now yearly" not in out["MAN-PUMP@A.md"]
    assert MARKER not in out["MAN-PUMP@B.md"]


def test_business_data_is_deterministic():
    from docgen import business
    cfg = DG.config.business
    assert business.prices(cfg, cfg["seed"]) == business.prices(cfg, cfg["seed"])
    assert business.budget(cfg, cfg["seed"]) == business.budget(cfg, cfg["seed"])
    rows = business.budget(cfg, cfg["seed"])
    for plant, total in cfg["budget"]["plants"].items():
        assert sum(r["budget"] for r in rows if r["plant"] == plant) == pytest.approx(total, rel=0.001)


def test_full_set_estimate_fits_the_budget():
    assert estimate_usd("claude-opus-5-5", 25000, [3000] * 10) < BUDGET.cap_usd


# ---------- the committed document set ----------

def test_committed_documents_cover_every_class_and_unit():
    index = load_index(DG.out)
    ids = {d.id for d in index.documents}
    for code, reg in DG.pack.registries.items():
        if code not in DG.config.plants:
            continue
        classes = {e.equipment_class for u in reg.units for e in u.equipment}
        for c in classes:
            assert any(i.startswith(f"doc:{code}:MAN-{c.upper().replace('_', '-')}@") for i in ids), c
        for u in reg.units:
            assert any(i.startswith(f"doc:{code}:SOP-{u.id.upper().replace('_', '-')}@") for i in ids), u.id
    for d in index.documents:
        assert (DG.out / d.file).exists(), d.file
        assert all((DG.out / a).exists() for a in d.attachments)


def test_committed_set_has_one_superseded_manual_with_a_different_interval():
    index = load_index(DG.out)
    old = [d for d in index.documents if d.status is DocStatus.SUPERSEDED]
    assert len(old) == 1
    new = next(d for d in index.documents if d.supersedes == old[0].id)
    a, b = (DG.out / old[0].file).read_text(), (DG.out / new.file).read_text()
    diff = {ln for ln in a.splitlines() if ln.startswith("| ")} ^ {ln for ln in b.splitlines() if ln.startswith("| ")}
    assert any("interval" in ln.lower() or "hours" in ln for ln in diff)


def test_committed_texts_use_only_real_identifiers(amm_run):
    from docgen.build import _known_ids
    from docgen.context import PlantFacts
    f = PlantFacts.load(DG, "AMM")
    known = _known_ids(f)
    bad = {}
    for p in sorted((DG.out / "AMM" / "raw").glob("*.md")):
        if u := unknown_identifiers(p.read_text(), known):
            bad[p.name] = u
    assert not bad, bad
