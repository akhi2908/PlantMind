"""LLM spend summaries for the Usage dashboard (DECISIONS.md 2026-12-18)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from agents import orchestrator


def _day_start(days: int) -> datetime:
    now = datetime.now(timezone.utc)
    return (now - timedelta(days=max(0, days - 1))).replace(hour=0, minute=0, second=0, microsecond=0)


def _empty_tokens() -> dict[str, int]:
    return {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0,
            "cache_creation_input_tokens": 0}


def _add_tokens(dst: dict[str, int], row: dict[str, Any]) -> None:
    for k in dst:
        dst[k] += int(row.get(k) or 0)


def summarize(conn, *, user_id: str, is_approver: bool, days: int = 7,
              session_id: str | None = None) -> dict[str, Any]:
    """Plant-wide plant-job spend for everyone; chat detail is the caller's unless approver.

    Approvers see all chat jobs; visitors see only `chat:<user_id>:*` plus plant aggregate.
    """
    days = max(1, min(int(days), 90))
    since = _day_start(days)
    chat_prefix = f"chat:{user_id}:"
    rows = conn.execute(
        "SELECT time, job, model, usd, note, agent, session_id, "
        "input_tokens, output_tokens, cache_read_input_tokens, cache_creation_input_tokens "
        "FROM llm_spend WHERE time >= %s ORDER BY time DESC",
        (since,),
    ).fetchall()

    visible: list[dict[str, Any]] = []
    for r in rows:
        job = r["job"] or ""
        is_plant = job.startswith("plant:")
        is_own_chat = job.startswith(chat_prefix)
        is_any_chat = job.startswith("chat:")
        if is_plant or is_own_chat or (is_approver and is_any_chat):
            visible.append(dict(r))

    by_day: dict[str, dict[str, Any]] = {}
    by_agent: dict[str, dict[str, Any]] = {}
    by_kind = {
        "chat": {"usd": 0.0, **_empty_tokens(), "calls": 0},
        "plant": {"usd": 0.0, **_empty_tokens(), "calls": 0},
        "other": {"usd": 0.0, **_empty_tokens(), "calls": 0},
    }
    total = {"usd": 0.0, **_empty_tokens(), "calls": 0}

    for r in visible:
        job = r["job"] or ""
        kind = "plant" if job.startswith("plant:") else "chat" if job.startswith("chat:") else "other"
        day = (r["time"].astimezone(timezone.utc) if r["time"].tzinfo else r["time"].replace(tzinfo=timezone.utc)
               ).strftime("%Y-%m-%d")
        agent = r.get("agent") or "_unknown"
        usd = float(r["usd"] or 0)

        bucket = by_day.setdefault(day, {"usd": 0.0, **_empty_tokens(), "calls": 0})
        bucket["usd"] += usd
        bucket["calls"] += 1
        _add_tokens(bucket, r)

        ab = by_agent.setdefault(agent, {"usd": 0.0, **_empty_tokens(), "calls": 0})
        ab["usd"] += usd
        ab["calls"] += 1
        _add_tokens(ab, r)

        by_kind[kind]["usd"] += usd
        by_kind[kind]["calls"] += 1
        _add_tokens(by_kind[kind], r)

        total["usd"] += usd
        total["calls"] += 1
        _add_tokens(total, r)

    chat = orchestrator.chat_budget(user_id, conn)
    plant = orchestrator.plant_budget(conn)
    recent = [{
        "time": r["time"].isoformat() if hasattr(r["time"], "isoformat") else r["time"],
        "job": r["job"], "model": r["model"], "usd": float(r["usd"] or 0),
        "note": r.get("note") or "", "agent": r.get("agent"),
        "session_id": r.get("session_id"),
        "input_tokens": int(r.get("input_tokens") or 0),
        "output_tokens": int(r.get("output_tokens") or 0),
        "cache_read_input_tokens": int(r.get("cache_read_input_tokens") or 0),
        "cache_creation_input_tokens": int(r.get("cache_creation_input_tokens") or 0),
    } for r in visible[:50]]

    def _round_bucket(b: dict[str, Any]) -> dict[str, Any]:
        return {**b, "usd": round(float(b["usd"]), 6)}

    return {
        "days": days,
        "since": since.isoformat(),
        "caps": {
            "chat_usd": chat.cap_usd,
            "chat_spent_usd": round(chat.spent(), 6),
            "chat_remaining_usd": round(chat.remaining(), 6),
            "plant_usd": plant.cap_usd,
            "plant_spent_usd": round(plant.spent(), 6),
            "plant_remaining_usd": round(plant.remaining(), 6),
        },
        "total": _round_bucket(total),
        "by_day": [{"day": d, **_round_bucket(by_day[d])} for d in sorted(by_day)],
        "by_agent": [{"agent": a, **_round_bucket(by_agent[a])}
                     for a in sorted(by_agent, key=lambda k: -by_agent[k]["usd"])],
        "by_kind": {k: _round_bucket(v) for k, v in by_kind.items()},
        "recent": recent,
        "session_id": session_id,
    }
