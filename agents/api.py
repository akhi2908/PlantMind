"""Agent API (FastAPI): the only way the front end reaches PlantMind.

Every route needs a signed-in user (`agents.auth`). A session belongs to the user who created it; its routes read
through that session's clock, so nothing after the clock is returned. Approving or rejecting a proposal needs the
`approver` role.

    uvicorn agents.api:app --reload
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field

from agents import read
from agents.auth import User, current_user
from agents.tools import core
from agents.tools.spec import TagHistoryInput
from shared.data import clock
from shared.db import connect

app = FastAPI(title="PlantMind agent API")


def _ctx(conn, sid: str, user: User) -> core.ToolContext:
    """The session's tool context, if it exists and belongs to the caller."""
    try:
        st = clock.state(conn, sid)
    except clock.ClockError:
        raise HTTPException(404, "unknown session")
    if st["user_id"] != user.id:
        raise HTTPException(404, "unknown session")
    return core.ToolContext(conn, sid)


def _json_clock(st: dict) -> dict[str, Any]:
    return {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in st.items()}


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/me")
def me(user: User = Depends(current_user)) -> dict[str, Any]:
    return {"user_id": user.id, "role": user.role, "is_approver": user.is_approver}


# ---------------------------------------------------------------- sessions and the clock

class NewSession(BaseModel):
    speed: float = Field(default=600.0, ge=0)
    mode: Literal["live", "replay"] = "live"


@app.post("/api/sessions")
def new_session(body: NewSession, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        try:
            sid = clock.create_session(conn, user.id, speed=body.speed, mode=body.mode)
        except clock.ClockError as e:
            raise HTTPException(503, str(e))
        return {"session_id": sid, **_json_clock(clock.state(conn, sid))}


@app.get("/api/sessions/{sid}/clock")
def get_clock(sid: str, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        _ctx(conn, sid, user)
        return _json_clock(clock.state(conn, sid))


JumpTarget = Literal["alert", "case", "fault", "upstream", "operator", "data_quality", "control_loop"]


class ClockAction(BaseModel):
    action: Literal["live", "replay", "play", "pause", "speed", "seek", "jump", "next_alert"]
    speed: float | None = None
    time: datetime | None = None
    target: JumpTarget = "alert"
    lead_minutes: float = Field(default=0, ge=0, le=24 * 60,
                                description="Jump this long before the record, then play, to watch it appear")


@app.post("/api/sessions/{sid}/clock")
def set_clock(sid: str, body: ClockAction, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        ctx = _ctx(conn, sid, user)
        st: dict[str, Any] = {}
        if body.action == "live":
            clock.go_live(conn, sid)
        elif body.action == "replay":
            clock.replay(conn, sid)
        elif body.action == "play":
            clock.play(conn, sid)
        elif body.action == "pause":
            clock.pause(conn, sid)
        elif body.action == "speed":
            if body.speed is None or body.speed < 0:
                raise HTTPException(422, "speed needs a value >= 0")
            clock.set_speed(conn, sid, body.speed)
        elif body.action == "seek":
            if body.time is None:
                raise HTTPException(422, "seek needs time")
            clock.seek(conn, sid, body.time)
        else:                                            # jump / next_alert
            target = "alert" if body.action == "next_alert" else body.target
            t = read.next_record_time(ctx, target)
            st["jumped"] = t is not None
            if t is not None:
                clock.seek(conn, sid, t - timedelta(minutes=body.lead_minutes))
                if body.lead_minutes:
                    clock.play(conn, sid)
        return {**_json_clock(clock.state(conn, sid)), **st}


# ---------------------------------------------------------------- plant, trends, alerts, KPIs

@app.get("/api/sessions/{sid}/plant")
def plant(sid: str, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        return read.plant(_ctx(conn, sid, user))


@app.get("/api/sessions/{sid}/tags")
def tags(sid: str, plant: str | None = None, user: User = Depends(current_user)) -> list[dict[str, Any]]:
    with connect() as conn:
        df = _ctx(conn, sid, user).reader.tags(plant)
        df = df[~df.role.isin(["SP", "MODE"])]
        return [{"tag_id": f"tag:{r.plant}:{r.tag}", "description": r.description, "units": r.units}
                for r in df.itertuples()]


@app.get("/api/sessions/{sid}/trend")
def trend(sid: str, tag_id: str, hours: float = Query(72, gt=0, le=24 * 60),
          start: datetime | None = None, end: datetime | None = None,
          resample_minutes: int = Query(10, ge=1, le=24 * 60),
          user: User = Depends(current_user)) -> dict[str, Any]:
    """Hours counts back from the plant clock. `start` (and optional `end`) is an explicit window, still capped
    at that clock, and is how the UI asks for the whole history or a chosen range."""
    with connect() as conn:
        ctx = _ctx(conn, sid, user)
        try:
            out = core.get_tag_history(ctx, TagHistoryInput(
                tag_id=tag_id, hours_back=hours, start=start, end=end, resample_minutes=resample_minutes))
        except core.ToolError as e:
            raise HTTPException(404, str(e))
        return out.model_dump(mode="json")


@app.get("/api/sessions/{sid}/alerts")
def alerts(sid: str, hours: float | None = None, plant: str | None = None, equipment_id: str | None = None,
           kind: str | None = None, limit: int = 200, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        kinds = set(kind.split(",")) if kind else None
        return read.alerts(_ctx(conn, sid, user), hours, plant, equipment_id, kinds, min(limit, 1000))


@app.get("/api/sessions/{sid}/kpis")
def kpis(sid: str, hours: float = 72, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        return read.kpis(_ctx(conn, sid, user), min(hours, 24 * 30))


class AnalyticsFields(BaseModel):
    fields: dict[str, Any] = Field(default_factory=dict)


@app.get("/api/sessions/{sid}/analytics/detector")
def analytics_detector(sid: str, plant: str, detector: str,
                       user: User = Depends(current_user)) -> dict[str, Any]:
    """Pack analytics settings for the detector that raised an alert (edit panel)."""
    with connect() as conn:
        _ctx(conn, sid, user)
    out = read.analytics_detector(plant, detector)
    if out is None:
        raise HTTPException(404, "unknown plant or detector")
    return out


@app.put("/api/sessions/{sid}/analytics/detector")
def save_analytics_detector(sid: str, plant: str, detector: str, body: AnalyticsFields,
                            user: User = Depends(current_user)) -> dict[str, Any]:
    """Save detector tuning overrides (visible in the edit panel; pack YAML remains source of truth)."""
    with connect() as conn:
        _ctx(conn, sid, user)
    out = read.save_analytics_detector(plant, detector, body.fields)
    if out is None:
        raise HTTPException(404, "unknown plant or detector")
    return out


# ---------------------------------------------------------------- analytics models (the detectors that write alerts)

class ModelFields(BaseModel):
    fields: dict[str, Any] = Field(default_factory=dict)


def _models():
    from analytics import catalog
    return catalog


@app.get("/api/sessions/{sid}/analytics/models")
def analytics_models(sid: str, user: User = Depends(current_user)) -> dict[str, Any]:
    """The models that write alerts, with the parameters the next run will use."""
    with connect() as conn:
        _ctx(conn, sid, user)
    try:
        return _models().list_models()
    except _models().SettingsError as e:
        raise HTTPException(422, str(e))


@app.get("/api/sessions/{sid}/analytics/models/{model_id}")
def analytics_model(sid: str, model_id: str, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        _ctx(conn, sid, user)
    try:
        out = _models().model_detail(model_id)
    except _models().SettingsError as e:
        raise HTTPException(422, str(e))
    if out is None:
        raise HTTPException(404, "unknown model")
    return out


@app.put("/api/sessions/{sid}/analytics/models/{model_id}")
def save_analytics_model(sid: str, model_id: str, body: ModelFields,
                         user: User = Depends(current_user)) -> dict[str, Any]:
    """Save parameter edits. They apply to every plant on the next analytics run."""
    with connect() as conn:
        _ctx(conn, sid, user)
    try:
        out = _models().save_model(model_id, body.fields)
    except _models().SettingsError as e:
        raise HTTPException(422, str(e))
    if out is None:
        raise HTTPException(404, "unknown model")
    return out


@app.delete("/api/sessions/{sid}/analytics/models/{model_id}")
def reset_analytics_model(sid: str, model_id: str, user: User = Depends(current_user)) -> dict[str, Any]:
    """Drop saved edits for this model. The pack values are what the next run uses."""
    with connect() as conn:
        _ctx(conn, sid, user)
    try:
        out = _models().reset_model(model_id)
    except _models().SettingsError as e:
        raise HTTPException(422, str(e))
    if out is None:
        raise HTTPException(404, "unknown model")
    return out


# ---------------------------------------------------------------- cases, work orders, graph

@app.get("/api/sessions/{sid}/cases")
def cases(sid: str, status: str | None = None, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        return read.cases(_ctx(conn, sid, user), status)


@app.get("/api/sessions/{sid}/cases/{case_id}")
def case(sid: str, case_id: str, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        out = read.case(_ctx(conn, sid, user), case_id)
        if out is None:
            raise HTTPException(404, "no such case at this plant time")
        return out


@app.get("/api/sessions/{sid}/work-orders")
def work_orders(sid: str, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        return read.work_orders(_ctx(conn, sid, user))


@app.get("/api/sessions/{sid}/graph")
def graph(sid: str, node_id: str, depth: int = 1, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        out = read.graph(_ctx(conn, sid, user), node_id, depth)
        if out is None:
            raise HTTPException(404, "no such node at this plant time")
        return out


@app.get("/api/sessions/{sid}/nodes")
def nodes(sid: str, type: str, plant: str | None = None, user: User = Depends(current_user)) -> list[dict]:
    with connect() as conn:
        try:
            return read.nodes(_ctx(conn, sid, user), type, plant)
        except ValueError:
            raise HTTPException(422, f"unknown node type {type!r}")


# ---------------------------------------------------------------- documents

@app.get("/api/sessions/{sid}/documents")
def documents(sid: str, node_id: str | None = None, user: User = Depends(current_user)) -> list[dict[str, Any]]:
    with connect() as conn:
        return read.documents(_ctx(conn, sid, user), node_id)


@app.get("/api/sessions/{sid}/documents/search")
def search(sid: str, q: str, node_id: str | None = None, k: int = 8,
           user: User = Depends(current_user)) -> list[dict[str, Any]]:
    with connect() as conn:
        return read.search(_ctx(conn, sid, user), q, node_id, max(1, min(k, 20)))


@app.get("/api/sessions/{sid}/documents/{doc_id}")
def document(sid: str, doc_id: str, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        out = read.document(_ctx(conn, sid, user), doc_id)
        if out is None:
            raise HTTPException(404, "no such document at this plant time")
        return out


# ---------------------------------------------------------------- proposals and approvals

@app.get("/api/sessions/{sid}/proposals")
def proposals(sid: str, status: str | None = None, user: User = Depends(current_user)) -> dict[str, Any]:
    with connect() as conn:
        return read.proposals(_ctx(conn, sid, user), status)


class Decision(BaseModel):
    decision: Literal["approve", "reject"]
    note: str | None = None


@app.post("/api/sessions/{sid}/proposals/{proposal_id}/decision")
def decide(sid: str, proposal_id: str, body: Decision, user: User = Depends(current_user)) -> dict[str, Any]:
    """Approve or reject a proposal. Approvers only; the rules (status, expiry, what an approval creates) live in
    `agents/approvals.py` (track D)."""
    if not user.is_approver:
        raise HTTPException(403, "only approvers can approve or reject proposals")
    with connect() as conn:
        _ctx(conn, sid, user)
        try:
            from agents import approvals
        except ImportError:
            raise HTTPException(501, "approvals are not built yet")
        try:
            return approvals.decide(conn, sid, proposal_id, approve=body.decision == "approve",
                                    user_id=user.id, role=user.role, note=body.note)
        except LookupError as e:
            raise HTTPException(404, str(e))
        except (ValueError, PermissionError) as e:
            raise HTTPException(409, str(e))


# ---------------------------------------------------------------- chat

class Chat(BaseModel):
    question: str
    agent: str | None = None          # a roster agent; None lets the chief allocate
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
    """The roster: static roles and capabilities. No plant data; useful before a session exists."""
    from agents.roster import public_roster
    return public_roster()


@app.get("/api/sessions/{sid}/chat")
def chat_log(sid: str, user: User = Depends(current_user)) -> list[dict[str, Any]]:
    with connect() as conn:
        _ctx(conn, sid, user)
        return conn.execute("SELECT role, content, plant_time, created_at FROM chat_messages WHERE session_id = %s "
                            "ORDER BY id", (sid,)).fetchall()


@app.post("/api/sessions/{sid}/chat")
def chat(sid: str, body: Chat, user: User = Depends(current_user)) -> dict[str, Any]:
    """Ask the roster. The chat budget and proposals are charged to the signed-in user."""
    import anthropic

    from agents import orchestrator
    from agents.roster import ROSTER
    from shared.llm_budget import BudgetExceeded
    if body.agent is not None and body.agent not in ROSTER:
        raise HTTPException(422, f"unknown agent; roster: {sorted(ROSTER)}")
    with connect() as conn:
        ctx = _ctx(conn, sid, user)
        user_id = user.id
        history = _chat_history(conn, sid)
        plant_time = ctx.reader.now()
        try:
            r = orchestrator.run(ctx, body.question, history=history, agent=body.agent,
                                 budget=orchestrator.chat_budget(user_id, conn),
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
                "usage": r.usage, "cost_usd": r.cost_usd, "stop_reason": r.stop_reason,
                "allotment_usd": r.allotment_usd, "allotment_reason": r.allotment_reason}


@app.get("/api/sessions/{sid}/usage")
def usage(sid: str, days: int = Query(default=7, ge=1, le=90),
          user: User = Depends(current_user)) -> dict[str, Any]:
    """Token and USD spend for the Usage dashboard. Plant jobs are shared; chat is the caller's
    (approvers see all chat jobs)."""
    from agents import usage as usage_mod
    with connect() as conn:
        _ctx(conn, sid, user)
        return usage_mod.summarize(conn, user_id=user.id, is_approver=user.is_approver,
                                   days=days, session_id=sid)
