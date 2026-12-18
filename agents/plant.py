"""Unattended plant agents (live database): when analytics open a case, the reliability agent reviews it and may
propose a work order for human approval. Runs on a schedule, under the plant's daily LLM budget ($3 a day, real
money, so wall-clock days; DECISIONS.md 2026-12-07/08), with the ledger in the database.

Each case is taken once (`plant_agent_runs`). When the budget is used up, the remaining cases wait for the next day;
cases older than `MAX_AGE` of plant time when first seen are skipped, so a long backfill doesn't spend the budget on
history. On first start (no case reviewed yet) the most recent open case is reviewed whatever its age, so a fresh
plant shows one agent review instead of none.

    python -m agents.plant [--once]
"""
from __future__ import annotations

import argparse
import time
from datetime import timedelta

import psycopg

from agents import orchestrator
from agents.tools.core import ToolContext
from knowledge.graph import PostgresGraph
from shared.data import clock
from shared.llm_budget import BudgetExceeded
from shared.schema import NodeType

AGENT = "reliability"
USER = "system:plant"
MAX_AGE = timedelta(days=2)
EVERY = timedelta(minutes=10)

QUESTION = ("Analytics opened case {case} ({title}) at {opened}. Review its evidence: the alerts, the trends of "
            "the tags involved, the suspected failure mode and its remaining-life estimate, past work orders on the "
            "same equipment and the manual. If the evidence supports it and no open work order or pending proposal "
            "already covers it, propose one work order with priority and estimated cost. Answer in a few lines: "
            "what you concluded and what, if anything, you proposed.")


def _session(conn: psycopg.Connection) -> str:
    """The plant agents' own live session (reused)."""
    row = conn.execute("SELECT session_id FROM plant_clock WHERE user_id = %s AND mode = 'live' LIMIT 1",
                       (USER,)).fetchone()
    return row["session_id"] if row else clock.create_session(conn, USER)


def pending_cases(conn: psycopg.Connection, sid: str) -> list:
    """Open cases opened by analytics that no plant agent has taken yet, oldest first."""
    view = PostgresGraph(conn).view(session_id=sid)
    taken = {r["case_id"] for r in conn.execute("SELECT case_id FROM plant_agent_runs").fetchall()}
    cases = [c for c in view.find_nodes(NodeType.CASE, props={"status": "open"}, limit=10000)
             if c.provenance.actor.startswith("analytic:") and c.id not in taken]
    return sorted(cases, key=lambda c: c.event_time)


def triage(conn: psycopg.Connection, client=None) -> dict:
    """Take each new case once, until the day's budget is used up. Returns counts."""
    sid = _session(conn)
    now = clock.now(conn, sid)
    budget = orchestrator.plant_budget(conn)
    out = {"done": 0, "skipped": 0, "failed": 0, "waiting": 0}
    cases = pending_cases(conn, sid)
    reviewed = conn.execute("SELECT EXISTS (SELECT 1 FROM plant_agent_runs WHERE status <> 'skipped') AS r"
                            ).fetchone()["r"]
    first = cases[-1].id if cases and not reviewed else None
    for c in cases:
        if now - c.event_time > MAX_AGE and c.id != first:
            conn.execute("INSERT INTO plant_agent_runs (case_id, agent, status, summary) VALUES (%s, %s, 'skipped', "
                         "'older than the agents'' horizon when first seen')", (c.id, AGENT))
            out["skipped"] += 1
            continue
        try:
            budget.check(orchestrator.CALL_ESTIMATE_USD)
        except BudgetExceeded:
            out["waiting"] += 1
            continue
        conn.execute("INSERT INTO plant_agent_runs (case_id, agent) VALUES (%s, %s)", (c.id, AGENT))
        q = QUESTION.format(case=c.id, title=c.props.get("title", ""), opened=f"{c.event_time:%Y-%m-%d %H:%M} UTC")
        try:
            # Always reliability for plant triage; chief still sizes the allotment from remaining plant budget.
            r = orchestrator.run(ToolContext(conn, sid), q, agent=AGENT, budget=budget,
                                 requested_by=f"agent:{AGENT}", client=client)
            status = "done"
        except Exception as e:                      # noqa: BLE001 - recorded and moved on, never retried blindly
            r, status = None, "failed"
            summary = f"{type(e).__name__}: {e}"[:2000]
        else:
            summary = r.text[:4000]
        conn.execute("UPDATE plant_agent_runs SET status = %s, usd = %s, summary = %s WHERE case_id = %s",
                     (status, r.cost_usd if r else None, summary, c.id))
        out[status] += 1
    return out


def main() -> None:
    from shared.db import connect, migrate

    ap = argparse.ArgumentParser(description="Unattended plant agents for a live database.")
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    with connect() as conn:
        migrate(conn)
        if not conn.execute("SELECT EXISTS (SELECT 1 FROM runs WHERE kind = 'live') AS l").fetchone()["l"]:
            raise SystemExit("not a live database: plant agents run only on live data")
        while True:
            t0 = time.time()
            if behind := clock.live_lag(conn):      # the simulator is still building history: cases would be old
                print(f"{time.strftime('%H:%M:%S')} waiting: the simulator is {behind} behind real time", flush=True)
            else:
                print(f"{time.strftime('%H:%M:%S')} {triage(conn)}", flush=True)
            if a.once:
                break
            time.sleep(max(0.0, EVERY.total_seconds() - (time.time() - t0)))


if __name__ == "__main__":
    main()
