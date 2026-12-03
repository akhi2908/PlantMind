-- Shared contract #5 (data layer): time series, demo clock, graph, text chunks.
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS vector;

-- ---------- time series ----------
-- Tag dictionary. series_key is the site-historian prefixed name, e.g. 'AMM:PI-501'.
CREATE TABLE ts_tags (
    series_key       text PRIMARY KEY,
    plant            text NOT NULL,
    tag              text NOT NULL,
    description      text NOT NULL,
    units            text NOT NULL,
    range_lo         double precision,
    range_hi         double precision,
    instrument_class text,
    role             text NOT NULL,
    loop             text,
    dcs_node         text
);

-- Points, long format, as in historian.parquet (swinging-door compressed, irregular timestamps).
-- Timestamps are already shifted to demo time. Never query directly: use shared.data.timeseries.
CREATE TABLE ts_points (
    series_key text NOT NULL,
    ts         timestamptz NOT NULL,
    value      double precision,
    quality    smallint NOT NULL,
    PRIMARY KEY (series_key, ts)
);
SELECT create_hypertable('ts_points', 'ts', chunk_time_interval => interval '7 days');

-- One loaded run per plant.
CREATE TABLE runs (
    plant          text PRIMARY KEY,
    source         text NOT NULL,            -- run folder it was loaded from
    original_start timestamptz NOT NULL,     -- run start before the time shift
    shift          interval NOT NULL,        -- added to every original timestamp
    start_ts       timestamptz NOT NULL,     -- demo time
    end_ts         timestamptz NOT NULL,
    loaded_at      timestamptz NOT NULL DEFAULT now()
);

-- ---------- demo clock: one row per user session ----------
-- Clock time = sim_anchor + (now() - wall_anchor) * speed while playing, else sim_anchor; capped at sim_end.
CREATE TABLE plant_clock (
    session_id  text PRIMARY KEY,
    user_id     text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    sim_start   timestamptz NOT NULL,
    sim_end     timestamptz NOT NULL,
    sim_anchor  timestamptz NOT NULL,
    wall_anchor timestamptz NOT NULL DEFAULT now(),
    speed       double precision NOT NULL DEFAULT 1.0 CHECK (speed >= 0),
    playing     boolean NOT NULL DEFAULT true
);

-- ---------- knowledge graph ----------
CREATE TABLE nodes (
    id          text PRIMARY KEY,
    type        text NOT NULL,
    props       jsonb NOT NULL,
    session_id  text,                         -- NULL = shared
    event_time  timestamptz,                  -- plant time; NULL = static
    source      text NOT NULL,
    confidence  real NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    actor       text NOT NULL,
    method      text,
    recorded_at timestamptz NOT NULL
);
CREATE INDEX nodes_type ON nodes (type);
CREATE INDEX nodes_session ON nodes (session_id);
CREATE INDEX nodes_event_time ON nodes (event_time);

CREATE TABLE edges (
    id          bigserial PRIMARY KEY,
    src         text NOT NULL REFERENCES nodes (id) ON DELETE CASCADE,
    dst         text NOT NULL REFERENCES nodes (id) ON DELETE CASCADE,
    type        text NOT NULL,
    props       jsonb NOT NULL DEFAULT '{}',
    session_id  text,
    source      text NOT NULL,
    confidence  real NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    actor       text NOT NULL,
    method      text,
    recorded_at timestamptz NOT NULL
);
CREATE UNIQUE INDEX edges_unique ON edges (src, dst, type, coalesce(session_id, ''));
CREATE INDEX edges_src ON edges (src);
CREATE INDEX edges_dst ON edges (dst);

-- Record numbers (ALR-000123 ...), shared across sessions so ids never collide.
CREATE SEQUENCE seq_alert;
CREATE SEQUENCE seq_case;
CREATE SEQUENCE seq_work_order;
CREATE SEQUENCE seq_proposal;

-- ---------- text chunks (vector search) ----------
-- Each chunk links to its document node and to every node it mentions. The embedding model (and so the
-- dimension) is chosen in the docgen track; the column is unconstrained until then.
CREATE TABLE chunks (
    id         bigserial PRIMARY KEY,
    doc_id     text NOT NULL REFERENCES nodes (id) ON DELETE CASCADE,
    seq        integer NOT NULL,
    text       text NOT NULL,
    node_ids   text[] NOT NULL DEFAULT '{}',
    embedding  vector,
    UNIQUE (doc_id, seq)
);
CREATE INDEX chunks_node_ids ON chunks USING gin (node_ids);
