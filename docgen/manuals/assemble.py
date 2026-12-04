"""Turn raw LLM bodies into controlled documents: header, revision history and (for manuals) the maintenance
interval table, which comes from the pack config so revisions differ exactly where the config says."""
from __future__ import annotations

from pathlib import Path

from knowledge.ingest.manifest import DocEntry

from docgen.config import DocgenConfig, Interval

MARKER = "<!-- MAINTENANCE_INTERVALS -->"


def header(e: DocEntry, cfg: DocgenConfig, history: list[tuple[str, str, str]]) -> str:
    number = e.id.split(":")[-1].split("@")[0]
    rows = "\n".join(f"| {r} | {d} | {note} |" for r, d, note in history)
    return (f"# {e.title}\n\n"
            f"| Document number | Revision | Date | Owner | Prepared by |\n|---|---|---|---|---|\n"
            f"| {number} | {e.revision} | {e.doc_date.isoformat()} | {cfg.company}, {cfg.document_owner} | {e.author} |\n\n"
            f"**Revision history**\n\n| Rev | Date | Change |\n|---|---|---|\n{rows}\n")


def interval_table(intervals: list[Interval], overrides: dict[str, str] | None = None) -> str:
    overrides = overrides or {}
    rows = "\n".join(f"| {i.task} | {overrides.get(i.task, i.interval)} |" for i in intervals)
    return "| Task | Interval |\n|---|---|\n" + rows


def with_intervals(body: str, table: str) -> str:
    if MARKER in body:
        return body.replace(MARKER, table)
    return body.rstrip() + "\n\n## Maintenance intervals\n\n" + table + "\n"


def assemble_manual(raw: str, current: DocEntry, versions: list[DocEntry], cfg: DocgenConfig,
                    equipment_class: str) -> dict[str, str]:
    """Returns {file: text} for the current revision and every superseded one of one manual."""
    spec = cfg.manuals.get(equipment_class)
    intervals = spec.intervals if spec else []
    older = {s.revision: s for s in cfg.superseded if s.equipment_class == equipment_class}
    ordered = sorted(versions, key=lambda v: v.doc_date)
    out = {}
    for i, v in enumerate(ordered):
        hist = []
        for w in ordered[: i + 1]:
            note = "First issue" if w is ordered[0] else next(
                (s.change_note for s in cfg.superseded if s.equipment_class == equipment_class
                 and s.revision == ordered[ordered.index(w) - 1].revision), "Revised")
            hist.append((w.revision, w.doc_date.isoformat(), note))
        overrides = older[v.revision].interval_overrides if v.revision in older else {}
        body = with_intervals(raw, interval_table(intervals, overrides)) if intervals else raw.replace(MARKER, "")
        out[v.file] = header(v, cfg, hist) + "\n" + body.strip() + "\n"
    return out


def assemble_sop(raw: str, e: DocEntry, cfg: DocgenConfig) -> str:
    return header(e, cfg, [(e.revision, e.doc_date.isoformat(), "Periodic review and update")]) + "\n" + raw.strip() + "\n"


def write(documents_dir: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = documents_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
