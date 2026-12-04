"""Draft a plant registry for human review.

    python -m onboarding.draft packs/<pack> <PLANT> --out <file.yaml> [--unit-dir <dir>] [--doc <file.md> ...]

Writes `<file.yaml>` (a registry; items carry sources and confidence) and `<file>.review.md` (items to check
first, and every tag assignment with its confidence). The draft passed the validator; it is not committed to the
pack or written to the graph. A reviewer edits it, removes the confidences they accept, and copies it to
`packs/<pack>/registry/<PLANT>.yaml`.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from shared.llm_budget import Budget
from shared.packs import load_pack

from onboarding.agent import DraftFailed, DraftResult, claude_caller, draft
from onboarding.inputs import gather

BUDGET = Budget("onboarding", cap_usd=5)


def _provenance_last(d: dict) -> dict:
    """Readable order for reviewers: the item first, its sources and confidence after."""
    return {k: v for k, v in d.items() if k not in ("sources", "confidence")} | \
        {k: d[k] for k in ("confidence", "sources") if k in d}


def registry_yaml(res: DraftResult, header: str) -> str:
    data = res.registry.model_dump(by_alias=True, exclude_none=True, mode="json")
    for i, u in enumerate(data["units"]):
        for j, e in enumerate(u["equipment"]):
            if not e.get("components"):
                e.pop("components", None)
            e["components"] = [_provenance_last(c) for c in e.get("components", [])] or None
            if e["components"] is None:
                del e["components"]
            u["equipment"][j] = _provenance_last(e)
        data["units"][i] = _provenance_last(u)
    comment = "".join(f"# {line}\n" if line else "#\n" for line in header.splitlines())
    return comment + yaml.safe_dump(data, sort_keys=False, width=120, allow_unicode=True)


def review_md(res: DraftResult, plant: str) -> str:
    lines = [f"# Onboarding draft for {plant}: review", "",
             f"Validator: {'passed' if res.report.ok else 'FAILED'} after {res.attempts} attempt(s); "
             f"cost ${res.usd:.2f}.", "", "## Check these first", "",
             "| Item | Proposal | Confidence | Reason |", "| --- | --- | --- | --- |"]
    lines += [f"| {r.item} | {r.proposal} | {r.confidence:.2f} | {r.reason} |"
              for r in sorted(res.review, key=lambda r: r.confidence)]
    lines += ["", "## Tag assignments", "", "| Tag | Owner | Confidence | Sources |", "| --- | --- | --- | --- |"]
    lines += [f"| {a.tag} | {a.owner} | {a.confidence:.2f} | {'; '.join(a.sources)} |"
              for a in sorted(res.assignments, key=lambda a: (a.confidence, a.tag))]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m onboarding.draft", description=__doc__.split("\n")[0])
    ap.add_argument("pack")
    ap.add_argument("plant")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--unit-dir", type=Path, help="simulator unit folder holding the HMI layout")
    ap.add_argument("--doc", action="append", type=Path, help="document to read (default: the run's *.md)")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    a = ap.parse_args(argv)

    pack = load_pack(a.pack)
    inp = gather(pack, a.plant, a.unit_dir, a.doc)
    print(f"{a.plant}: {len(inp.tags)} tags, {len(inp.seed.equipment)} seed equipment, "
          f"documents {list(inp.documents)}; onboarding spend so far ${BUDGET.spent():.2f} of ${BUDGET.cap_usd:.2f}")
    try:
        res = draft(pack, inp, claude_caller(BUDGET, a.effort))
    except DraftFailed as e:
        print(e, file=sys.stderr)
        return 1
    header = (f"DRAFT registry for plant {a.plant}, written by the onboarding agent for human review.\n"
              f"Not reviewed. Items carry sources and confidence; see {a.out.stem}.review.md.")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(registry_yaml(res, header))
    review = a.out.with_suffix(".review.md")
    review.write_text(review_md(res, a.plant))
    print(f"wrote {a.out} and {review}: {res.attempts} attempt(s), ${res.usd:.2f}, "
          f"{len(res.review)} review item(s); onboarding total ${BUDGET.spent():.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
