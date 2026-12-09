-- Live integration (DECISIONS.md 2026-12-09): the simulator's latest values, its operator journal, and run kinds.

-- The latest value of every tag (the historian snapshot), not yet archived in ts_points. Batch runs leave it empty.
CREATE TABLE ts_snapshot (
    series_key text PRIMARY KEY,
    ts         timestamptz NOT NULL,
    value      double precision,
    quality    smallint NOT NULL
);

-- Operator entries: setpoint, mode and output changes with who made them. series_key is a tag key, or a site
-- marker such as 'SITE' (an upgrade seam, previous and value NULL).
CREATE TABLE ts_journal (
    id         bigserial PRIMARY KEY,
    ts         timestamptz NOT NULL,
    series_key text NOT NULL,
    previous   double precision,
    value      double precision,
    user_name  text NOT NULL,
    note       text NOT NULL DEFAULT ''
);
CREATE INDEX ts_journal_ts ON ts_journal (ts);

-- batch: a recorded run, time-shifted; live: written by the live simulator, real UTC, end_ts moves with each write.
ALTER TABLE runs ADD COLUMN kind text NOT NULL DEFAULT 'batch' CHECK (kind IN ('batch', 'live'));
