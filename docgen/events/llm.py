"""Generate record bodies with the Message Batches API (half price), under the `docgen` spend cap.

State is kept in `var/docgen/records_batches.json`, so an interrupted run resumes by collecting the open batch
instead of paying again. Bodies are written to `documents/<PLANT>/records/raw/<key>.md` and committed, so writing
records again (e.g. after reloading the site) costs nothing.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from docgen.events.config import Records
from docgen.events.prompts import RecordJob
from shared.env import ROOT
from shared.llm_budget import Budget, cost_usd

STATE = ROOT / "var" / "docgen" / "records_batches.json"
BUDGET = Budget("docgen", cap_usd=10)
EST_OUTPUT_TOKENS = 3000            # low effort: short thinking plus a 150-300 word body


def _state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {"batches": {}}


def _save(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2))


def build_requests(rec: Records, systems: dict[str, list[dict]], jobs: list[RecordJob]) -> tuple[list[Request], float]:
    llm = rec.config.llm
    reqs, est, cached = [], 0.0, set()
    for j in jobs:
        system = systems[j.plant]
        sys_t, user_t = len(system[0]["text"]) / 4, len(j.user) / 4
        first = j.plant not in cached
        cached.add(j.plant)
        est += cost_usd(llm.model, {"input_tokens": user_t, "output_tokens": EST_OUTPUT_TOKENS,
                                    ("cache_creation_input_tokens" if first else "cache_read_input_tokens"): sys_t},
                        batch=True)
        reqs.append(Request(custom_id=j.key, params=MessageCreateParamsNonStreaming(
            model=llm.model, max_tokens=llm.max_tokens, system=system, output_config={"effort": llm.effort},
            messages=[{"role": "user", "content": j.user}])))
    return reqs, est


def submit(rec: Records, systems: dict[str, list[dict]], jobs: list[RecordJob]) -> str:
    reqs, est = build_requests(rec, systems, jobs)
    BUDGET.check(est)
    print(f"submitting {len(reqs)} requests, estimated ${est:.2f}; docgen spent ${BUDGET.spent():.2f} of "
          f"${BUDGET.cap_usd:.2f}")
    batch = anthropic.Anthropic().messages.batches.create(requests=reqs)
    st = _state()
    st["batches"][batch.id] = {"collected": False,
                               "jobs": {j.key: str(rec.raw_path(j.plant, j.key)) for j in jobs}}
    _save(st)
    print("batch", batch.id)
    return batch.id


def open_batches() -> list[str]:
    return [b for b, v in _state()["batches"].items() if not v["collected"]]


def collect(batch_id: str, poll_s: int = 30) -> dict:
    """Wait for a batch, charge its usage to the budget, write raw bodies. Returns a usage report."""
    client = anthropic.Anthropic()
    st = _state()
    info = st["batches"][batch_id]
    if info["collected"]:
        return info.get("report", {})
    while (b := client.messages.batches.retrieve(batch_id)).processing_status != "ended":
        c = b.request_counts
        print(f"  {b.processing_status}: {c.processing} processing, {c.succeeded} done", flush=True)
        time.sleep(poll_s)
    report = {"requests": {}, "usd": 0.0}
    for r in client.messages.batches.results(batch_id):
        cid = r.custom_id
        if r.result.type != "succeeded":
            report["requests"][cid] = {"status": r.result.type}
            continue
        msg = r.result.message
        usd = BUDGET.charge(msg.model, msg.usage, batch=True, note=f"records {cid}")
        report["usd"] += usd
        u = msg.usage
        report["requests"][cid] = {"status": msg.stop_reason, "usd": round(usd, 4), "input": u.input_tokens,
                                   "output": u.output_tokens, "cache_read": u.cache_read_input_tokens or 0}
        text = "".join(b.text for b in msg.content if b.type == "text").strip()
        if msg.stop_reason != "end_turn" or not text:
            continue
        path = Path(info["jobs"][cid])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n")
    report["usd"] = round(report["usd"], 4)
    info["collected"], info["report"] = True, report
    _save(st)
    return report
