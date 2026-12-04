"""Docgen command line.

    python -m docgen prompts  packs/<pack>                  # write the prompts to var/docgen/ and estimate cost
    python -m docgen generate packs/<pack> [--only ID,...]  # batch-generate missing LLM bodies (spends budget)
    python -m docgen collect                                # finish an interrupted batch
    python -m docgen build    packs/<pack>                  # assemble documents, P&IDs, business data, index (no LLM)
"""
from __future__ import annotations

import argparse
import json

from shared.env import ROOT
from shared.packs import load_pack

from docgen.config import Docgen
from docgen.context import PlantFacts


def _facts(dg: Docgen) -> dict[str, PlantFacts]:
    return {p: PlantFacts.load(dg, p) for p in dg.config.plants if p in dg.pack.registries}


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m docgen")
    ap.add_argument("cmd", choices=["prompts", "generate", "collect", "build"])
    ap.add_argument("pack", nargs="?")
    ap.add_argument("--only", help="comma-separated job ids (e.g. AMM-MAN-COMPRESSOR)")
    ap.add_argument("--force", action="store_true", help="regenerate bodies that already exist")
    a = ap.parse_args()

    from docgen.catalog import llm_jobs
    from docgen.manuals import batch

    if a.cmd == "collect":
        for b in batch.open_batches():
            print(json.dumps(batch.collect(b), indent=1))
        return
    dg = Docgen(load_pack(a.pack))
    facts = _facts(dg)
    if a.cmd == "build":
        from docgen.build import build_all
        build_all(dg, facts)
        return
    jobs = [j for f in facts.values() for j in llm_jobs(f)]
    if a.only:
        wanted = set(a.only.split(","))
        jobs = [j for j in jobs if j.custom_id in wanted]
    if not a.force:
        jobs = [j for j in jobs if not (dg.out / j.raw_file).exists()]
    if a.cmd == "prompts":
        from docgen.manuals.prompts import system_blocks, user_prompt
        out = ROOT / "var" / "docgen"
        out.mkdir(parents=True, exist_ok=True)
        for p, f in facts.items():
            (out / f"{p}-system.md").write_text(system_blocks(f)[0]["text"])
        for j in jobs:
            (out / f"{j.custom_id}.md").write_text(user_prompt(facts[j.plant], j))
        _, est = batch.build_requests(facts, jobs) if jobs else (None, 0.0)
        print(f"{len(jobs)} jobs: {[j.custom_id for j in jobs]}\nestimate ${est:.2f}; prompts in {out}")
        return
    if not jobs:
        print("nothing to generate")
        return
    if pending := batch.open_batches():
        raise SystemExit(f"open batch {pending}: run `python -m docgen collect` first")
    bid = batch.submit(facts, jobs, dg.out, label=",".join(j.custom_id for j in jobs))
    print(json.dumps(batch.collect(bid), indent=1))


if __name__ == "__main__":
    main()
