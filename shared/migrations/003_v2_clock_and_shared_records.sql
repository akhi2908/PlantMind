-- contracts-v2 (DECISIONS.md 2026-12-07): live and replay clocks, shared agent records, chat history.

-- A session's clock follows the data ('live') or is anchored and played by the user ('replay'). Its window is the
-- data's window, read from `runs` at query time (latest = min(end_ts) over plants; the live ingest path moves
-- end_ts forward), so the fixed per-session copies go.
ALTER TABLE plant_clock ADD COLUMN mode text NOT NULL DEFAULT 'live' CHECK (mode IN ('live', 'replay'));
ALTER TABLE plant_clock DROP COLUMN sim_start, DROP COLUMN sim_end;

-- Chat history is private to a session (agent records are shared and live in the graph).
CREATE TABLE chat_messages (
    id         bigserial PRIMARY KEY,
    session_id text NOT NULL REFERENCES plant_clock (session_id) ON DELETE CASCADE,
    plant_time timestamptz NOT NULL,          -- session clock when the message was sent
    role       text NOT NULL CHECK (role IN ('user', 'assistant')),
    content    jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX chat_messages_session ON chat_messages (session_id, id);
