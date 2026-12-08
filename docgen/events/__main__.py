"""Event-driven records command line (see docgen/events/__init__.py).

    python -m docgen.events plan     packs/<pack> [--until ISO]            # what would be written; LLM cost estimate
    python -m docgen.events prompts  packs/<pack> [--until ISO]            # write prompts to var/docgen/records/
    python -m docgen.events generate packs/<pack> [--until ISO] [--only KEY,...] [--force]
    python -m docgen.events collect                                        # finish an interrupted batch
    python -m docgen.events write    packs/<pack> [--until ISO] [--rebuild]
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime

from shared.env import ROOT


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m docgen.events")
    ap.add_argument("cmd", choices=["plan", "prompts", "generate", "collect", "write"])
    ap.add_argument("pack", nargs="?")
    ap.add_argument("--until", type=datetime.fromisoformat, help="plant time (default: the data's latest time)")
    ap.add_argument("--only", help="comma-separated record keys")
    ap.add_argument("--force", action="store_true", help="regenerate bodies that already exist")
    ap.add_argument("--rebuild", action="store_true", help="delete every record this writer wrote, then write")
    a = ap.parse_args()

    from docgen.events import llm
    if a.cmd == "collect":
        for b in llm.open_batches():
            print(json.dumps(llm.collect(b), indent=1))
        return

    from docgen.events.collect import collect
    from docgen.events.config import Records
    from docgen.events.plan import plan
    from docgen.events.prompts import jobs, system_blocks
    from knowledge.graph import PostgresGraph
    from shared.db import connect
    from shared.packs import load_pack

    rec = Records(load_pack(a.pack))
    with connect() as conn:
        graph = PostgresGraph(conn)
        rp = plan(collect(conn, graph, rec.pack, a.until), rec.config)
        if a.cmd == "write":
            from docgen.events.write import write_records
            print(write_records(conn, graph, rec, rp, rebuild=a.rebuild))
            return
        todo = jobs(rec, rp)
        if a.only:
            wanted = set(a.only.split(","))
            todo = [j for j in todo if j.key in wanted]
        if not a.force:
            todo = [j for j in todo if not rec.raw_path(j.plant, j.key).exists()]
        systems = {p: system_blocks(rec, conn, p) for p in {j.plant for j in todo}}

    tl = rp.timeline
    print(f"until {tl.until}: {len(tl.cases)} cases, {len(tl.alerts)} alerts, {len(tl.actions)} operator actions; "
          f"{len(rp.work_orders)} work orders ({sum(w.closed_at is not None for w in rp.work_orders)} closed), "
          f"{len(rp.shifts)} shift logs ({sum(not s.quiet for s in rp.shifts)} busy)")
    if a.cmd == "prompts":
        out = ROOT / "var" / "docgen" / "records"
        out.mkdir(parents=True, exist_ok=True)
        for p, s in systems.items():
            (out / f"{p}-system.md").write_text(s[0]["text"])
        for j in todo:
            (out / f"{j.key}.md").write_text(j.user)
        print(f"prompts in {out}")
    _, est = llm.build_requests(rec, systems, todo) if todo else (None, 0.0)
    print(f"{len(todo)} bodies to generate, estimate ${est:.2f}; docgen spent ${llm.BUDGET.spent():.2f} of "
          f"${llm.BUDGET.cap_usd:.2f}")
    if a.cmd != "generate" or not todo:
        return
    if pending := llm.open_batches():
        raise SystemExit(f"open batch {pending}: run `python -m docgen.events collect` first")
    bid = llm.submit(rec, systems, todo)
    print(json.dumps(llm.collect(bid), indent=1))


if __name__ == "__main__":
    main()
