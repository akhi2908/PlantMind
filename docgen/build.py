"""Assemble every document of a pack from committed raw bodies and code-generated data, and write the index.
No LLM: safe to re-run at any time."""
from __future__ import annotations

import json
from datetime import date

from knowledge.ingest.manifest import DocEntry, DocumentIndex, write_index
from shared.schema import NodeType, make_id

from docgen import business, pid
from docgen.catalog import code_of, doc_id, llm_jobs, manual_entries, manual_number, sop_entries
from docgen.config import Docgen
from docgen.context import PlantFacts
from docgen.manuals.assemble import assemble_manual, assemble_sop, header, write
from docgen.manuals.prompts import unknown_identifiers


def _known_ids(f: PlantFacts) -> set[str]:
    known = set(f.tags) | set(f.equipment) | {s.loop for s in f.tags.values() if s.loop}
    return known | {t.split(".")[0] for t in f.tags}


def build_plant(dg: Docgen, f: PlantFacts) -> tuple[list[DocEntry], list[str]]:
    docs, problems = [], []
    out = dg.out
    raw = {j.custom_id: out / j.raw_file for j in llm_jobs(f)}
    known = _known_ids(f)
    for path in raw.values():
        if path.exists():
            bad = unknown_identifiers(path.read_text(), known)
            if bad:
                problems.append(f"{path.name}: unknown identifiers {bad}")

    manuals = manual_entries(f)
    for cls in f.classes_in_use():
        rp = raw[f"{f.plant}-{manual_number(cls)}"]
        versions = [e for e in manuals if e.id.split(":")[-1].startswith(manual_number(cls) + "@")]
        if not rp.exists():
            problems.append(f"no body yet for {rp.stem}")
            continue
        write(out, assemble_manual(rp.read_text(), versions[0], versions, dg.config, f.plant, cls))
        docs += versions
    for e in sop_entries(f):
        rp = raw[f"{f.plant}-{e.id.split(':')[-1].split('@')[0]}"]
        if not rp.exists():
            problems.append(f"no body yet for {rp.stem}")
            continue
        write(out, {e.file: assemble_sop(rp.read_text(), e, dg.config)})
        docs.append(e)

    # P&ID
    p = pid.build(f)
    meta = dg.config.sop_defaults
    num = dg.config.plants[f.plant].drawing_number
    base = f"{f.plant}/pid/{num}@A"
    e = DocEntry(id=doc_id(f.plant, num, "A"), doc_type="pid", title=f"P&ID {num}: {f.plant_name}", revision="A",
                 doc_date=meta.doc_date, author="Engineering, drawing office", file=f"{base}.md",
                 attachments=[f"{base}.svg", f"{base}.json"],
                 describes=[make_id(NodeType.PLANT, f.plant)]
                 + [make_id(NodeType.EQUIPMENT, x["id"], f.plant) for x in p["equipment"]])
    write(out, {e.file: header(e, dg.config, [("A", str(meta.doc_date), "Issued for operation")]) + "\n"
                + pid.describe_markdown(p, f),
                f"{base}.svg": pid.render_svg(p, "A", str(meta.doc_date), dg.config.company),
                f"{base}.json": json.dumps(p, indent=1) + "\n"})
    docs.append(e)

    # Spare parts
    bcfg = dg.config.business
    if bcfg.get("spare_parts"):
        rows = business.spare_parts(f, bcfg, bcfg["seed"])
        stem = f"business/{f.plant}-spare-parts"
        e = DocEntry(id=doc_id(f.plant, "BUS-SPARES", "A"), doc_type="business_data",
                     title=f"Critical spare parts stock list, {f.plant_name}", revision="A",
                     doc_date=bcfg["doc_date"], author=bcfg["author"], file=f"{stem}.md",
                     attachments=[f"{stem}.csv"], describes=[make_id(NodeType.PLANT, f.plant)])
        write(out, {e.file: header(e, dg.config, [("A", str(bcfg["doc_date"]), "Stock count")]) + "\n"
                    + business.spare_parts_markdown(rows, f), f"{stem}.csv": business._csv(rows)})
        docs.append(e)
    return docs, problems


def build_site(dg: Docgen) -> list[DocEntry]:
    bcfg, docs = dg.config.business, []
    site = make_id(NodeType.SITE, dg.pack.manifest.site.id)
    hist = [("A", str(bcfg.get("doc_date")), "Issued")]
    if bcfg.get("budget"):
        rows = business.budget(bcfg, bcfg["seed"])
        y = bcfg["budget"]["year"]
        stem = f"business/maintenance-budget-{y}"
        plants = [make_id(NodeType.PLANT, p) for p in bcfg["budget"]["plants"] if p in dg.pack.registries]
        e = DocEntry(id=doc_id(None, f"BUS-BUDGET-{y}", "A"), doc_type="business_data",
                     title=f"Maintenance budget {y}", revision="A", doc_date=bcfg["doc_date"], author=bcfg["author"],
                     file=f"{stem}.md", attachments=[f"{stem}.csv"], describes=[site] + plants)
        write(dg.out, {e.file: header(e, dg.config, hist) + "\n" + business.budget_markdown(rows, bcfg),
                       f"{stem}.csv": business._csv(rows)})
        docs.append(e)
    if bcfg.get("prices"):
        rows = business.prices(bcfg, bcfg["seed"])
        stem = "business/prices"
        e = DocEntry(id=doc_id(None, "BUS-PRICES", "A"), doc_type="business_data",
                     title="Feedstock, utility and product prices (monthly)", revision="A",
                     doc_date=bcfg["doc_date"], author=bcfg["author"], file=f"{stem}.md",
                     attachments=[f"{stem}.csv"], describes=[site])
        write(dg.out, {e.file: header(e, dg.config, hist) + "\n" + business.prices_markdown(rows, bcfg),
                       f"{stem}.csv": business._csv(rows)})
        docs.append(e)
    return docs


def build_all(dg: Docgen, facts: dict[str, PlantFacts]) -> DocumentIndex:
    docs, problems, spares = [], [], []
    for plant, f in facts.items():
        d, p = build_plant(dg, f)
        docs += d
        problems += p
        if dg.config.business.get("spare_parts"):
            spares.append({"plant": plant, "file": f"business/{plant}-spare-parts.csv"})
    docs += build_site(dg)
    index = DocumentIndex(pack=dg.pack.name, documents=docs, spare_parts=spares)
    write_index(dg.out, index)
    print(f"{len(docs)} documents indexed in {dg.out / 'index.yaml'}")
    for p in problems:
        print("warning:", p)
    return index
