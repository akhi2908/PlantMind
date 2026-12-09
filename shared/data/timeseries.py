"""The clock-capped time-series read API. The only way services read ts_points.

A reader is bound either to a user session (cap = that session's clock) or to an explicit `as_of` time
(analytics replaying the run step by step). No method returns a point after the cap. Semantics mirror
ProcessSimulator's `Historian` client: query (optionally resampled to the mean of good values), latest,
events (setpoint and mode changes from SP/MODE tags), journal (operator entries with the user, live data only).

Live data has a snapshot (`ts_snapshot`): each tag's latest value, archived into ts_points one scan later. Reads see
the archived points plus the snapshot, so a trend reaches the clock.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import pandas as pd
import psycopg

from shared.data import clock
from shared.schema.timeseries import OperatorEvent, Quality


# Archived points plus snapshot rows not (yet) archived. Postgres pushes the outer filters into both branches.
_POINTS = ("(SELECT series_key, ts, value, quality FROM ts_points UNION ALL "
           "SELECT s.series_key, s.ts, s.value, s.quality FROM ts_snapshot s WHERE NOT EXISTS "
           "(SELECT 1 FROM ts_points a WHERE a.series_key = s.series_key AND a.ts = s.ts))")


class TimeSeriesReader:
    def __init__(self, conn: psycopg.Connection, *, session_id: str | None = None, as_of: datetime | None = None):
        if (session_id is None) == (as_of is None):
            raise ValueError("give exactly one of session_id or as_of")
        self.conn, self.session_id, self._as_of = conn, session_id, as_of

    def now(self) -> datetime:
        return clock.now(self.conn, self.session_id) if self.session_id else self._as_of

    def tags(self, plant: str | None = None) -> pd.DataFrame:
        sql = "SELECT * FROM ts_tags" + (" WHERE plant = %s" if plant else "") + " ORDER BY series_key"
        return pd.DataFrame(self.conn.execute(sql, (plant,) if plant else ()).fetchall())

    def query(self, series_keys: str | list[str], start: datetime | None = None, end: datetime | None = None,
              resample: str | timedelta | None = None) -> pd.DataFrame:
        """Long frame (series_key, timestamp, value, quality); or, with `resample` (e.g. '5min'), the mean of
        good-quality values per interval (series_key, timestamp, value)."""
        keys = [series_keys] if isinstance(series_keys, str) else list(series_keys)
        cap = self.now()
        end = min(end, cap) if end is not None else cap
        start = start if start is not None else datetime.min.replace(tzinfo=cap.tzinfo)
        if resample is None:
            rows = self.conn.execute(
                f"SELECT series_key, ts AS timestamp, value, quality FROM {_POINTS} p "
                "WHERE series_key = ANY(%s) AND ts >= %s AND ts <= %s ORDER BY series_key, ts",
                (keys, start, end)).fetchall()
            return pd.DataFrame(rows, columns=["series_key", "timestamp", "value", "quality"])
        step = pd.Timedelta(resample).to_pytimedelta()
        rows = self.conn.execute(
            f"SELECT series_key, time_bucket(%s, ts) AS timestamp, avg(value) AS value FROM {_POINTS} p "
            "WHERE series_key = ANY(%s) AND ts >= %s AND ts <= %s AND quality = %s "
            "GROUP BY 1, 2 ORDER BY 1, 2", (step, keys, start, end, int(Quality.GOOD))).fetchall()
        return pd.DataFrame(rows, columns=["series_key", "timestamp", "value"])

    def latest(self, series_keys: list[str] | None = None) -> pd.DataFrame:
        """Most recent point of each tag at or before the cap."""
        cap = self.now()
        where = "AND series_key = ANY(%s)" if series_keys else ""
        params = (cap, series_keys) if series_keys else (cap,)
        rows = self.conn.execute(
            f"SELECT DISTINCT ON (series_key) series_key, ts AS timestamp, value, quality FROM {_POINTS} p "
            f"WHERE ts <= %s {where} ORDER BY series_key, ts DESC", params).fetchall()
        return pd.DataFrame(rows, columns=["series_key", "timestamp", "value", "quality"])

    def events(self, start: datetime | None = None, end: datetime | None = None,
               plant: str | None = None) -> list[OperatorEvent]:
        """Setpoint and mode changes (operator entries), from SP/MODE tags with good quality."""
        cap = self.now()
        end = min(end, cap) if end is not None else cap
        rows = self.conn.execute(
            "SELECT series_key, timestamp, previous, value FROM ("
            "  SELECT p.series_key, p.ts AS timestamp, p.value,"
            "         lag(p.value) OVER (PARTITION BY p.series_key ORDER BY p.ts) AS previous"
            "  FROM ts_points p JOIN ts_tags t USING (series_key)"
            "  WHERE t.role IN ('SP', 'MODE') AND p.quality = 0 AND p.ts <= %s"
            + (" AND t.plant = %s" if plant else "") +
            ") x WHERE previous IS NOT NULL AND value <> previous"
            + (" AND timestamp >= %s" if start else "") + " ORDER BY timestamp",
            tuple(v for v in (end, plant, start) if v is not None)).fetchall()
        return [OperatorEvent(**r) for r in rows]

    def journal(self, start: datetime | None = None, end: datetime | None = None) -> pd.DataFrame:
        """Operator entries up to the cap (live data): timestamp, series_key, previous, value, user, note. Entries
        with series_key 'SITE' mark site-wide events such as a simulator upgrade."""
        cap = self.now()
        end = min(end, cap) if end is not None else cap
        rows = self.conn.execute(
            "SELECT ts AS timestamp, series_key, previous, value, user_name AS user, note FROM ts_journal "
            "WHERE ts <= %s" + (" AND ts >= %s" if start else "") + " ORDER BY ts, id",
            (end, start) if start else (end,)).fetchall()
        return pd.DataFrame(rows, columns=["timestamp", "series_key", "previous", "value", "user", "note"])

    def hourly(self, series_keys: str | list[str], start: datetime | None = None,
               end: datetime | None = None) -> pd.DataFrame:
        """Hourly means of good values (series_key, timestamp, value), kept beyond the raw data's retention in a
        live database (`ts_hourly`). Only whole hours before the cap."""
        keys = [series_keys] if isinstance(series_keys, str) else list(series_keys)
        cap = self.now()
        end = min(end, cap) if end is not None else cap
        if self.conn.execute("SELECT to_regclass('ts_hourly') IS NOT NULL AS ok").fetchone()["ok"] is False:
            return self.query(keys, start, end, resample="1h")
        rows = self.conn.execute(
            "SELECT series_key, ts AS timestamp, value FROM ts_hourly WHERE series_key = ANY(%s) "
            "AND ts + interval '1 hour' <= %s" + (" AND ts >= %s" if start else "") + " ORDER BY 1, 2",
            (keys, end, start) if start else (keys, end)).fetchall()
        return pd.DataFrame(rows, columns=["series_key", "timestamp", "value"])
