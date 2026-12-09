-- Operations (DECISIONS.md 2026-12-09): the LLM spend ledger in the database, so the daily caps hold across the
-- API and the plant agents' service and across restarts; and which cases the unattended plant agents have taken.
CREATE TABLE llm_spend (
    id     bigserial PRIMARY KEY,
    time   timestamptz NOT NULL DEFAULT now(),
    job    text NOT NULL,                 -- e.g. chat:<user>:<UTC date>, plant:<UTC date>
    model  text NOT NULL,
    batch  boolean NOT NULL DEFAULT false,
    usd    double precision NOT NULL,
    note   text NOT NULL DEFAULT ''
);
CREATE INDEX llm_spend_job ON llm_spend (job);

CREATE TABLE plant_agent_runs (
    case_id    text PRIMARY KEY,
    agent      text NOT NULL,
    started_at timestamptz NOT NULL DEFAULT now(),
    status     text NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'done', 'failed', 'skipped')),
    usd        double precision,
    summary    text
);
