-- Live analytics (DECISIONS.md 2026-12-09): baseline versions. Version 1 learns from the first days of live data;
-- each later version learns from the period before its valid_from, leaving out times with alerts, cases and
-- simulator upgrades. Detection from valid_from until the next version uses it.
CREATE TABLE analytics_baselines (
    version     integer PRIMARY KEY,
    valid_from  timestamptz NOT NULL UNIQUE,
    learn_start timestamptz NOT NULL,
    exclude     jsonb NOT NULL DEFAULT '{}',   -- {plant: [[from, to], ...]}
    method      text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
