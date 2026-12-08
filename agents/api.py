"""Agent API (FastAPI): the only way the front end reaches PlantMind: sessions and clock, tags, trends, alerts,
chat with the agent roster, and the slice's bare page. Login, proposals and the approval endpoint come with track
E (`agents.auth`), which calls `agents.approvals.decide`.

    uvicorn agents.api:app --reload
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from psycopg.types.json import Jsonb
from pydantic import BaseModel

from agents.tools import core
from agents.tools.spec import FindAlertsInput, TagHistoryInput
from shared.data import clock
from shared.db import connect

app = FastAPI(title="PlantMind agent API")
PAGE = Path(__file__).resolve().parents[1] / "web" / "slice" / "index.html"


def _ctx(conn, sid: str) -> core.ToolContext:
    try:
        clock.now(conn, sid)
    except clock.ClockError:
        raise HTTPException(404, "unknown session")
    return core.ToolContext(conn, sid)


@app.get("/")
def page() -> FileResponse:
    return FileResponse(PAGE)


class NewSession(BaseModel):
    user_id: str = "demo"
    speed: float = 600.0
    mode: Literal["live", "replay"] = "live"


@app.post("/api/sessions")
def new_session(body: NewSession) -> dict[str, Any]:
    with connect() as conn:
        sid = clock.create_session(conn, body.user_id, speed=body.speed, mode=body.mode)
        return {"session_id": sid, **clock.state(conn, sid)}


@app.get("/api/sessions/{sid}/clock")
def get_clock(sid: str) -> dict[str, Any]:
    with connect() as conn:
        try:
            return clock.state(conn, sid)
        except clock.ClockError:
            raise HTTPException(404, "unknown session")


class ClockAction(BaseModel):
    action: Literal["live", "replay", "play", "pause", "speed", "seek", "next_alert"]
    speed: float | None = None
    time: datetime | None = None


@app.post("/api/sessions/{sid}/clock")
def set_clock(sid: str, body: ClockAction) -> dict[str, Any]:
    with connect() as conn:
        _ctx(conn, sid)
        if body.action == "live":
            clock.go_live(conn, sid)
        elif body.action == "replay":
            clock.replay(conn, sid)
        elif body.action == "play":
            clock.play(conn, sid)
        elif body.action == "pause":
            clock.pause(conn, sid)
        elif body.action == "speed":
            clock.set_speed(conn, sid, body.speed or 0)
        elif body.action == "seek":
            if body.time is None:
                raise HTTPException(422, "seek needs time")
            clock.seek(conn, sid, body.time)
        elif body.action == "next_alert":
            t = clock.next_event_time(conn, sid, "alert")
            if t is not None:
                clock.seek(conn, sid, t)
        return clock.state(conn, sid)


@app.get("/api/sessions/{sid}/tags")
def tags(sid: str, plant: str | None = None) -> list[dict[str, Any]]:
    with connect() as conn:
        df = _ctx(conn, sid).reader.tags(plant)
        df = df[~df.role.isin(["SP", "MODE"])]
        return [{"tag_id": f"tag:{r.plant}:{r.tag}", "description": r.description, "units": r.units}
                for r in df.itertuples()]


@app.get("/api/sessions/{sid}/trend")
def trend(sid: str, tag_id: str, hours: float = 72, resample_minutes: int = 10) -> dict[str, Any]:
    with connect() as conn:
        ctx = _ctx(conn, sid)
        try:
            out = core.get_tag_history(ctx, TagHistoryInput(tag_id=tag_id, hours_back=hours,
                                                            resample_minutes=resample_minutes))
        except core.ToolError as e:
            raise HTTPException(404, str(e))
        return out.model_dump(mode="json")


@app.get("/api/sessions/{sid}/alerts")
def alerts(sid: str, hours: float = 24 * 30) -> dict[str, Any]:
    with connect() as conn:
        return core.find_alerts(_ctx(conn, sid), FindAlertsInput(hours_back=hours, limit=100)).model_dump(mode="json")


class Chat(BaseModel):
    question: str
    agent: str | None = None          # a roster agent; None lets the supervisor route
    history: list[dict[str, Any]] = []   # ignored: history is kept per session in chat_messages


def _chat_history(conn, sid: str, turns: int = 10) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT role, content FROM chat_messages WHERE session_id = %s ORDER BY id DESC LIMIT %s",
                        (sid, 2 * turns)).fetchall()
    msgs = [{"role": r["role"], "content": r["content"]["text"]} for r in reversed(rows)]
    while msgs and msgs[0]["role"] != "user":
        msgs.pop(0)
    return msgs


@app.get("/api/agents")
def agents() -> list[dict[str, Any]]:
    from agents.roster import ROSTER
    return [{"name": a.name, "title": a.title, "covers": a.covers} for a in ROSTER.values()]


@app.get("/api/sessions/{sid}/chat")
def chat_log(sid: str) -> list[dict[str, Any]]:
    with connect() as conn:
        _ctx(conn, sid)
        return conn.execute("SELECT role, content, plant_time, created_at FROM chat_messages WHERE session_id = %s "
                            "ORDER BY id", (sid,)).fetchall()


@app.post("/api/sessions/{sid}/chat")
def chat(sid: str, body: Chat) -> dict[str, Any]:
    """Ask the roster. The chat budget and proposals are charged to the session's user (track E's login supplies
    the verified user once it merges)."""
    import anthropic

    from agents import orchestrator
    from agents.roster import ROSTER
    from shared.llm_budget import BudgetExceeded
    if body.agent is not None and body.agent not in ROSTER:
        raise HTTPException(422, f"unknown agent; roster: {sorted(ROSTER)}")
    with connect() as conn:
        ctx = _ctx(conn, sid)
        user_id = clock.state(conn, sid)["user_id"]
        history = _chat_history(conn, sid)
        plant_time = ctx.reader.now()
        try:
            r = orchestrator.run(ctx, body.question, history=history, agent=body.agent,
                                 budget=orchestrator.chat_budget(user_id),
                                 requested_by=f"user:{user_id}")
        except BudgetExceeded:
            raise HTTPException(429, "today's chat budget is used up; try again tomorrow")
        except anthropic.AuthenticationError:
            raise HTTPException(503, "LLM not configured: set ANTHROPIC_API_KEY")
        except anthropic.APIError as e:
            raise HTTPException(502, f"LLM error: {e}")
        conn.execute("INSERT INTO chat_messages (session_id, plant_time, role, content) VALUES "
                     "(%s, %s, 'user', %s), (%s, %s, 'assistant', %s)",
                     (sid, plant_time, Jsonb({"text": body.question}), sid, plant_time,
                      Jsonb({"text": r.text, "agent": r.agent, "tool_calls": r.tool_calls})))
        return {"answer": r.text, "agent": r.agent, "routed": r.routed, "tool_calls": r.tool_calls,
                "usage": r.usage, "cost_usd": r.cost_usd, "stop_reason": r.stop_reason}
