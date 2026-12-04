"""Generate document bodies with the Message Batches API (half price), under the job's spend cap.

State is kept in `var/docgen/batches.json`, so an interrupted run resumes by collecting the open batch instead of
paying again. Raw bodies are written to `documents/<PLANT>/raw/<custom_id>.md` and committed.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from shared.env import ROOT
from shared.llm_budget import Budget, cost_usd

from docgen.catalog import LlmJob
from docgen.context import PlantFacts
from docgen.manuals.prompts import system_blocks, user_prompt

STATE = ROOT / "var" / "docgen" / "batches.json"
BUDGET = Budget("docgen", cap_usd=10)

# Rough per-request estimate before a pilot exists: ~4 chars per token in, thinking + body out.
EST_OUTPUT_TOKENS = 12000


def _state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {"batches": {}}


def _save(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2))


def estimate_usd(model: str, system_chars: int, user_chars: list[int], output_tokens: int = EST_OUTPUT_TOKENS) -> float:
    """Batch cost estimate. Assumes the system prefix is written to cache once and read by the rest."""
    sys_t = system_chars / 4
    usage_first = {"cache_creation_input_tokens": sys_t, "input_tokens": user_chars[0] / 4, "output_tokens": output_tokens}
    total = cost_usd(model, usage_first, batch=True)
    for uc in user_chars[1:]:
        total += cost_usd(model, {"cache_read_input_tokens": sys_t, "input_tokens": uc / 4,
                                  "output_tokens": output_tokens}, batch=True)
    return total


def build_requests(facts: dict[str, PlantFacts], jobs: list[LlmJob]) -> tuple[list[Request], float]:
    llm = next(iter(facts.values())).dg.config.llm
    reqs, est = [], 0.0
    for plant in {j.plant for j in jobs}:
        f = facts[plant]
        system = system_blocks(f)
        pj = [j for j in jobs if j.plant == plant]
        users = [user_prompt(f, j) for j in pj]
        est += estimate_usd(llm.model, len(system[0]["text"]), [len(u) for u in users])
        for j, u in zip(pj, users):
            reqs.append(Request(custom_id=j.custom_id, params=MessageCreateParamsNonStreaming(
                model=llm.model, max_tokens=llm.max_tokens, system=system,
                output_config={"effort": llm.effort},
                messages=[{"role": "user", "content": u}])))
    return reqs, est


def submit(facts: dict[str, PlantFacts], jobs: list[LlmJob], documents_dir: Path, label: str) -> str:
    reqs, est = build_requests(facts, jobs)
    BUDGET.check(est)
    print(f"submitting {len(reqs)} requests, estimated ${est:.2f}; docgen spent ${BUDGET.spent():.2f} of "
          f"${BUDGET.cap_usd:.2f}")
    batch = anthropic.Anthropic().messages.batches.create(requests=reqs)
    st = _state()
    st["batches"][batch.id] = {"label": label, "documents_dir": str(documents_dir), "collected": False,
                               "jobs": {j.custom_id: j.raw_file for j in jobs}}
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
    docs = Path(info["documents_dir"])
    report = {"requests": {}, "usd": 0.0}
    for r in client.messages.batches.results(batch_id):
        cid = r.custom_id
        if r.result.type != "succeeded":
            report["requests"][cid] = {"status": r.result.type}
            continue
        msg = r.result.message
        usd = BUDGET.charge(msg.model, msg.usage, batch=True, note=cid)
        report["usd"] += usd
        u = msg.usage
        report["requests"][cid] = {
            "status": msg.stop_reason, "usd": round(usd, 4), "input": u.input_tokens, "output": u.output_tokens,
            "cache_read": u.cache_read_input_tokens or 0, "cache_write": u.cache_creation_input_tokens or 0}
        text = "".join(b.text for b in msg.content if b.type == "text").strip()
        if msg.stop_reason != "end_turn" or not text:
            continue
        path = docs / info["jobs"][cid]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n")
    info["collected"], info["report"] = True, report
    _save(st)
    return report
