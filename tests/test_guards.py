"""Guard tests for the non-negotiable rules: process-agnostic core, and no answer keys."""
import re
from pathlib import Path

import pandas as pd
import pytest

from shared.packs import load_pack
from simulator_service.adapters.plantsim import PlantSimAdapter

from .conftest import PACK, ROOT, synthetic_run

CORE = ["shared", "knowledge", "analytics", "agents", "web", "simulator_service", "onboarding"]
# Generic words that may appear in pack names and in core code alike.
GENERIC = {"plant", "unit", "equipment", "component", "control", "valve", "flow", "level", "bearing", "drive",
           "seal", "product", "gas", "loop", "feed", "bundle", "tube", "catalyst", "fouling", "compressor",
           "vessel", "reactor", "exchanger", "pressure", "temperature", "water", "cooling", "heat", "recovery",
           "purge", "steam", "generator", "transmitter", "poisoning", "separation", "makeup", "recycle",
           "compression", "quench", "site", "complex", "demo", "synthesis", "process", "speed", "variable",
           "fresh", "capacity", "efficiency", "reading", "stiction",
           # ordinary words in web code (JavaScript keywords, CSS values), not process names
           "export", "bottom", "middle", "ratio"}


# The web front end is core too (track E): its source files, not installed or built output.
WEB_SOURCE = ("*.ts", "*.tsx", "*.js", "*.mjs", "*.css", "*.html")
WEB_SKIP = {"node_modules", ".next", "out", "build"}


def core_files():
    for d in CORE:
        yield from (ROOT / d).rglob("*.py")
    for pattern in WEB_SOURCE:
        yield from (f for f in (ROOT / "web").rglob(pattern) if not WEB_SKIP & set(f.relative_to(ROOT).parts))


def pack_vocabulary() -> set[str]:
    """Process-specific words and phrases taken from the pack: names of plants, units, equipment, failure modes."""
    p = load_pack(PACK)
    names = [p.manifest.title] + [pl.name for pl in p.manifest.plants]
    for reg in p.registries.values():
        for u in reg.units:
            names.append(u.name)
            for e in u.equipment:
                names += [e.name] + [c.name for c in e.components]
    names += [fm.name for fm in p.failure_modes.failure_modes]
    vocab = {n.lower() for n in names if len(n.split()) > 1}
    for n in names:
        vocab |= {w for w in re.findall(r"[a-z]{5,}", n.lower()) if w not in GENERIC}
    return vocab


def test_no_process_names_in_core():
    vocab = pack_vocabulary()
    assert vocab, "pack vocabulary is empty"
    hits = []
    for f in core_files():
        text = f.read_text().lower()
        for term in vocab:
            if re.search(rf"\b{re.escape(term)}\b", text):
                hits.append(f"{f.relative_to(ROOT)}: {term!r}")
    assert not hits, "process-specific names in core code:\n" + "\n".join(hits)


def test_no_answer_key_access_in_code():
    pattern = re.compile(r"answer_key|site_streams|scenarios/|\"key\"\s*/|/\s*\"key\"")
    hits = [str(f.relative_to(ROOT)) for f in core_files() if pattern.search(f.read_text())]
    assert not hits, f"code refers to answer keys or scenario files: {hits}"


def test_adapter_never_opens_key(tmp_path):
    run = synthetic_run(days=0.1)
    run.points.to_parquet(tmp_path / "historian.parquet")
    pd.DataFrame([t.model_dump() for t in run.tags]).to_csv(tmp_path / "tags.csv", index=False)
    key = tmp_path / "key"
    key.mkdir()
    (key / "answer_key.json").write_text("{}")
    key.chmod(0)                       # any attempt to read it fails
    try:
        r = PlantSimAdapter().open_run(tmp_path)
        assert len(r.points) == len(run.points)
    finally:
        key.chmod(0o755)
