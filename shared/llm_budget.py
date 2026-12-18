"""Spend caps for offline LLM jobs (docgen, onboarding) and shared service caps (chat, plant agents).

    budget = Budget("docgen", cap_usd=10)
    budget.check(estimate_usd=0.2)                 # raises BudgetExceeded if spent + estimate > cap
    msg = client.messages.create(...)
    budget.charge(msg.model, msg.usage, batch=False, note="manual K-401", agent="chief")

The ledger is `var/llm_spend.jsonl` (gitignored) for offline jobs; `python -m shared.llm_budget` prints spend per
job. Services that share a cap (the API's chat, the unattended plant agents) pass a database connection instead
(`Budget(job, cap, conn=conn)`): the ledger is then the `llm_spend` table, so caps hold across containers and
restarts.
Prices are list prices per million tokens; update PRICES when models or prices change.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from shared.env import ROOT

LEDGER = ROOT / "var" / "llm_spend.jsonl"

# USD per million tokens: input, output, cache read, cache write (5-minute TTL). Batch is half of each.
PRICES: dict[str, tuple[float, float, float, float]] = {
    "claude-opus-5-5": (4.0, 20.0, 0.20, 5.0),
}

TOKEN_KEYS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


class BudgetExceeded(RuntimeError):
    pass


def _usage_tokens(usage: Any) -> dict[str, int]:
    get = (lambda k: usage.get(k) or 0) if isinstance(usage, dict) else (lambda k: getattr(usage, k, 0) or 0)
    return {k: int(get(k) or 0) for k in TOKEN_KEYS}


def cost_usd(model: str, usage: Any, batch: bool = False) -> float:
    if model not in PRICES:
        raise KeyError(f"no price for model {model}; add it to shared.llm_budget.PRICES")
    p_in, p_out, p_read, p_write = PRICES[model]
    t = _usage_tokens(usage)
    usd = (t["input_tokens"] * p_in + t["output_tokens"] * p_out
           + t["cache_read_input_tokens"] * p_read + t["cache_creation_input_tokens"] * p_write) / 1e6
    return usd / 2 if batch else usd


@dataclass
class Budget:
    job: str
    cap_usd: float
    ledger: Path = LEDGER
    conn: Any = None                 # a psycopg connection: the ledger is the llm_spend table

    def spent(self) -> float:
        if self.conn is not None:
            return float(self.conn.execute("SELECT coalesce(sum(usd), 0) AS s FROM llm_spend WHERE job = %s",
                                           (self.job,)).fetchone()["s"])
        if not self.ledger.exists():
            return 0.0
        return sum(r["usd"] for r in map(json.loads, self.ledger.read_text().splitlines()) if r["job"] == self.job)

    def remaining(self) -> float:
        return self.cap_usd - self.spent()

    def check(self, estimate_usd: float = 0.0) -> None:
        if self.spent() + estimate_usd > self.cap_usd:
            raise BudgetExceeded(f"{self.job}: spent ${self.spent():.2f} of ${self.cap_usd:.2f}; "
                                 f"next call estimated at ${estimate_usd:.2f}")

    def charge(self, model: str, usage: Any, batch: bool = False, note: str = "", *,
               agent: str | None = None, session_id: str | None = None) -> float:
        usd = cost_usd(model, usage, batch)
        tokens = _usage_tokens(usage)
        if self.conn is not None:
            self.conn.execute(
                "INSERT INTO llm_spend (job, model, batch, usd, note, agent, session_id, "
                "input_tokens, output_tokens, cache_read_input_tokens, cache_creation_input_tokens) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (self.job, model, batch, round(usd, 6), note, agent, session_id,
                 tokens["input_tokens"], tokens["output_tokens"],
                 tokens["cache_read_input_tokens"], tokens["cache_creation_input_tokens"]))
            return usd
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger.open("a") as f:
            f.write(json.dumps({
                "time": datetime.now(timezone.utc).isoformat(), "job": self.job, "model": model,
                "batch": batch, "usd": round(usd, 6), "note": note, "agent": agent,
                "session_id": session_id, **tokens,
            }) + "\n")
        return usd


def report(ledger: Path = LEDGER) -> dict[str, float]:
    out: dict[str, float] = defaultdict(float)
    if ledger.exists():
        for r in map(json.loads, ledger.read_text().splitlines()):
            out[r["job"]] += r["usd"]
    return dict(out)


if __name__ == "__main__":
    for job, usd in sorted(report(Path(sys.argv[1]) if len(sys.argv) > 1 else LEDGER).items()):
        print(f"{job:20s} ${usd:8.2f}")
