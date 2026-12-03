"""Per-session demo clock (table plant_clock).

Clock time = sim_anchor + (now - wall_anchor) * speed while playing, else sim_anchor, capped at sim_end.
Nothing has to run in the background: the clock is computed when read. Every change re-anchors.
"""
from __future__ import annotations

import uuid
from datetime import datetime

import psycopg

_NOW_SQL = """
    LEAST(sim_end, CASE WHEN playing
        THEN sim_anchor + (now() - wall_anchor) * speed
        ELSE sim_anchor END)
"""


class ClockError(LookupError):
    pass


def run_window(conn: psycopg.Connection) -> tuple[datetime, datetime]:
    """Demo-time window covered by every loaded plant."""
    row = conn.execute("SELECT max(start_ts) AS s, min(end_ts) AS e FROM runs").fetchone()
    if row is None or row["s"] is None:
        raise ClockError("no runs loaded")
    return row["s"], row["e"]


def create_session(conn: psycopg.Connection, user_id: str, speed: float = 60.0,
                   start_at: datetime | None = None, playing: bool = True) -> str:
    start, end = run_window(conn)
    session_id = f"s-{uuid.uuid4().hex[:12]}"
    conn.execute(
        "INSERT INTO plant_clock (session_id, user_id, sim_start, sim_end, sim_anchor, speed, playing) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (session_id, user_id, start, end, max(start, min(start_at or start, end)), speed, playing))
    return session_id


def now(conn: psycopg.Connection, session_id: str) -> datetime:
    row = conn.execute(f"SELECT {_NOW_SQL} AS t FROM plant_clock WHERE session_id = %s", (session_id,)).fetchone()
    if row is None:
        raise ClockError(f"unknown session {session_id!r}")
    return row["t"]


def state(conn: psycopg.Connection, session_id: str) -> dict:
    row = conn.execute(f"SELECT session_id, user_id, sim_start, sim_end, speed, playing, {_NOW_SQL} AS now "
                       "FROM plant_clock WHERE session_id = %s", (session_id,)).fetchone()
    if row is None:
        raise ClockError(f"unknown session {session_id!r}")
    return row


def _reanchor(conn: psycopg.Connection, session_id: str, sets: str, params: tuple) -> None:
    cur = conn.execute(f"UPDATE plant_clock SET sim_anchor = {_NOW_SQL}, wall_anchor = now() "
                       "WHERE session_id = %s", (session_id,))
    if cur.rowcount == 0:
        raise ClockError(f"unknown session {session_id!r}")
    if sets:
        conn.execute(f"UPDATE plant_clock SET {sets} WHERE session_id = %s", (*params, session_id))


def set_speed(conn: psycopg.Connection, session_id: str, speed: float) -> None:
    if speed < 0:
        raise ValueError("speed must be >= 0")
    _reanchor(conn, session_id, "speed = %s", (speed,))


def pause(conn: psycopg.Connection, session_id: str) -> None:
    _reanchor(conn, session_id, "playing = false", ())


def play(conn: psycopg.Connection, session_id: str) -> None:
    _reanchor(conn, session_id, "playing = true", ())


def seek(conn: psycopg.Connection, session_id: str, t: datetime) -> None:
    """Move the clock. Moving backwards is allowed (the user rewinds)."""
    _reanchor(conn, session_id, "sim_anchor = GREATEST(sim_start, LEAST(sim_end, %s))", (t,))


def next_event_time(conn: psycopg.Connection, session_id: str, node_type: str = "alert") -> datetime | None:
    """Plant time of the next shared or session-own record of a type after the clock (for 'jump to next event')."""
    t = now(conn, session_id)
    row = conn.execute("SELECT min(event_time) AS t FROM nodes WHERE type = %s AND event_time > %s "
                       "AND (session_id IS NULL OR session_id = %s)", (node_type, t, session_id)).fetchone()
    return row["t"]
