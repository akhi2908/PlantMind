-- Live integration (DECISIONS.md 2026-12-09): approved changes sent to the live plant. The simulator's engine reads
-- pending commands through PlantMind's inbox (simulator_service/live.py) at its next scan and marks each applied or
-- rejected; agents/approvals.py copies the result onto the proposal.
CREATE TABLE plant_commands (
    id           bigserial PRIMARY KEY,
    proposal_id  text NOT NULL UNIQUE,
    series_key   text NOT NULL,              -- e.g. '<plant>:<loop>.SP', '.MODE' or '.OP'
    value        double precision NOT NULL,
    user_name    text NOT NULL,              -- the approver, as written in the plant's journal
    note         text NOT NULL DEFAULT '',
    submitted_at timestamptz NOT NULL DEFAULT now(),
    status       text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'applied', 'rejected')),
    handled_at   timestamptz,                -- plant time of the scan that handled it
    reason       text,                       -- why the plant rejected it
    synced       boolean NOT NULL DEFAULT false   -- result copied onto the proposal
);
CREATE INDEX plant_commands_pending ON plant_commands (id) WHERE status = 'pending';
