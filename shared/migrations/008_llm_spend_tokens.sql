-- Agents from scratch (DECISIONS.md 2026-12-18): token counts and agent/session on the spend ledger
-- so the Usage dashboard can show who spent what, not only USD totals.
ALTER TABLE llm_spend
    ADD COLUMN IF NOT EXISTS agent text,
    ADD COLUMN IF NOT EXISTS session_id text,
    ADD COLUMN IF NOT EXISTS input_tokens bigint NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS output_tokens bigint NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS cache_read_input_tokens bigint NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS cache_creation_input_tokens bigint NOT NULL DEFAULT 0;

CREATE INDEX IF NOT EXISTS llm_spend_time ON llm_spend (time);
CREATE INDEX IF NOT EXISTS llm_spend_agent ON llm_spend (agent) WHERE agent IS NOT NULL;
CREATE INDEX IF NOT EXISTS llm_spend_session ON llm_spend (session_id) WHERE session_id IS NOT NULL;
