"""Per-session plant clock (table plant_clock), contracts-v2.

A session's clock is in one of two modes:
- `live`: follows the wall clock, capped at the data's latest time (for batch runs, the run's end).
- `replay`: the time machine. Clock = sim_anchor + (now - wall_anchor) * speed while playing, else sim_anchor.
Both are held inside the data window: [max start, min end] over the loaded plants (`runs`), read at query time,
so live data that moves `runs.end_ts` forward moves every clock's cap with it. Never past the data's latest time.

Nothing runs in the background: the clock is computed when read. Play, pause, speed and seek switch the session
to replay (re-anchored at its current time); `go_live` switches it back.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Literal

import psycopg

Mode = Literal["live", "replay"]

_WINDOW = "(SELECT max(start_ts) AS ws, min(end_ts) AS we FROM runs) w"
_NOW_SQL = """
    GREATEST(w.ws, LEAST(w.we, CASE WHEN c.mode = 'live' THEN now()
        WHEN c.playing THEN c.sim_anchor + (now() - c.wall_anchor) * c.speed
        ELSE c.sim_anchor END))
"""


class ClockError(LookupError):
    pass


def run_window(conn: psycopg.Connection) -> tuple[datetime, datetime]:
    """Plant-time window covered by every loaded plant: (first time, data's latest time)."""
    row = conn.execute("SELECT max(start_ts) AS s, min(end_ts) AS e FROM runs").fetchone()
    if row is None or row["s"] is None:
        raise ClockError("no runs loaded")
    return row["s"], row["e"]


def create_session(conn: psycopg.Connection, user_id: str, speed: float = 60.0,
                   start_at: datetime | None = None, playing: bool = True, mode: Mode = "live") -> str:
    """New session. Live by default; `mode='replay'` starts at `start_at` (default: the start of the data)."""
    if mode not in ("live", "replay"):
        raise ValueError(f"unknown clock mode {mode!r}")
    start, end = run_window(conn)
    session_id = f"s-{uuid.uuid4().hex[:12]}"
    conn.execute(
        "INSERT INTO plant_clock (session_id, user_id, sim_anchor, speed, playing, mode) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (session_id, user_id, max(start, min(start_at or start, end)), speed, playing, mode))
    return session_id


def now(conn: psycopg.Connection, session_id: str) -> datetime:
    row = conn.execute(f"SELECT {_NOW_SQL} AS t FROM plant_clock c, {_WINDOW} WHERE c.session_id = %s",
                       (session_id,)).fetchone()
    if row is None:
        raise ClockError(f"unknown session {session_id!r}")
    return row["t"]


def state(conn: psycopg.Connection, session_id: str) -> dict:
    """Clock state. `live_time` is where a live clock would be; `behind_live` how far this clock trails it."""
    row = conn.execute(
        f"SELECT c.session_id, c.user_id, c.mode, w.ws AS sim_start, w.we AS sim_end, c.speed, c.playing, "
        f"{_NOW_SQL} AS now, GREATEST(w.ws, LEAST(w.we, now())) AS live_time "
        f"FROM plant_clock c, {_WINDOW} WHERE c.session_id = %s", (session_id,)).fetchone()
    if row is None:
        raise ClockError(f"unknown session {session_id!r}")
    row["behind_live_s"] = max(0.0, (row["live_time"] - row["now"]).total_seconds())
    return row


def _reanchor(conn: psycopg.Connection, session_id: str, sets: str, params: tuple) -> None:
    """Freeze the current clock time into the anchor and switch to replay, then apply `sets`."""
    cur = conn.execute(f"UPDATE plant_clock c SET sim_anchor = {_NOW_SQL}, wall_anchor = now(), mode = 'replay' "
                       f"FROM {_WINDOW} WHERE c.session_id = %s", (session_id,))
    if cur.rowcount == 0:
        raise ClockError(f"unknown session {session_id!r}")
    if sets:
        conn.execute(f"UPDATE plant_clock c SET {sets} FROM {_WINDOW} WHERE c.session_id = %s",
                     (*params, session_id))


def go_live(conn: psycopg.Connection, session_id: str) -> None:
    """Back to live: the clock follows the data's latest time again."""
    if conn.execute("UPDATE plant_clock SET mode = 'live' WHERE session_id = %s", (session_id,)).rowcount == 0:
        raise ClockError(f"unknown session {session_id!r}")


def replay(conn: psycopg.Connection, session_id: str) -> None:
    """Switch to replay at the current time, keeping speed and play state."""
    _reanchor(conn, session_id, "", ())


def set_speed(conn: psycopg.Connection, session_id: str, speed: float) -> None:
    if speed < 0:
        raise ValueError("speed must be >= 0")
    _reanchor(conn, session_id, "speed = %s", (speed,))


def pause(conn: psycopg.Connection, session_id: str) -> None:
    _reanchor(conn, session_id, "playing = false", ())


def play(conn: psycopg.Connection, session_id: str) -> None:
    _reanchor(conn, session_id, "playing = true", ())


def seek(conn: psycopg.Connection, session_id: str, t: datetime) -> None:
    """Move the clock (replay). Moving backwards is allowed (the user rewinds); never past the data's latest time."""
    _reanchor(conn, session_id, "sim_anchor = GREATEST(w.ws, LEAST(w.we, %s))", (t,))


def next_event_time(conn: psycopg.Connection, session_id: str, node_type: str = "alert") -> datetime | None:
    """Plant time of the next shared or session-own record of a type after the clock (for 'jump to next event')."""
    t = now(conn, session_id)
    row = conn.execute("SELECT min(event_time) AS t FROM nodes WHERE type = %s AND event_time > %s "
                       "AND (session_id IS NULL OR session_id = %s)", (node_type, t, session_id)).fetchone()
    return row["t"]


CAUGHT_UP = timedelta(minutes=15)


def live_lag(conn: psycopg.Connection) -> timedelta | None:
    """How far live data trails real time, if more than `CAUGHT_UP`: the simulator is still building its history or
    catching up after a stop, and scheduled workers wait. None once caught up, and for batch data."""
    lag = conn.execute("SELECT now() - max(end_ts) AS lag FROM runs WHERE kind = 'live'").fetchone()["lag"]
    return lag if lag is not None and lag > CAUGHT_UP else None
