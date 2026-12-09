# Part 4: live integration (plan for review)

Source: `docs/requests/recommended-changes.md`, part 4. Approved 2026-12-09. Built on contracts-v2 (live and replay clocks, shared records).

## Decisions to approve

1. **The engine writes into PlantMind's database through PlantMind's writer and inbox (approved 2026-12-09).**
   ProcessSimulator's `LiveSite` runs in its own `simulator` container (image from the pinned releases, site file
   `sites/live.yaml`, output folder on its own volume). A PlantMind start script passes it a writer that writes
   TimescaleDB and an inbox over PlantMind's approvals (`LiveSite(site, out, writer=..., inbox=...)`, its documented
   interface: no change to ProcessSimulator).
   - The answer key, checkpoint and site file stay on the simulator's volume. PlantMind's API, agents, analytics and
     web containers only connect to the database and never mount that volume.
   - Rejected: one container for both (the key on the agents' filesystem, a process supervisor, deploys restart the
     plant); PlantMind tailing `site.sqlite` (needs a shared volume holding the key); reading `site.sqlite` directly
     (a second data store beside TimescaleDB).
2. **One database per source.** A live deployment uses its own database (`plantmind_live`); batch demo databases
   stay as they are. Batch and live records never mix, and the clock window (from `runs`) stays simple.
3. **Approved changes reach the plant only in a live deployment.** Rule 8 ("logged only until live mode exists")
   becomes: in a live database an approved setpoint, mode or output proposal is submitted to the inbox; in batch it
   stays logged only. CLAUDE.md updated to match.
4. **Normal events are pack settings, read by generic core mechanisms** (no process names in core):
   - known operating states (a condition on one tag, e.g. FI-105 above 100 t/h, explains changes on listed tags);
   - small steps ignored (below a fraction of span, 1.5 %, on PVs and indicators);
   - quiet minutes after a journal seam (tag `SITE`, user `system`);
   - tags that must not be targeted by proposals (`UREA:FIC-102.SP`, reset by a cascade every scan).

## Work, in four PRs

### PR 1. Live writer (contract 4 and the data layer)

- Migration 004:
  - `ts_snapshot` (latest value per tag);
  - `ts_journal` (ts, tag, previous, value, user, note);
  - `runs.kind` (`batch` or `live`).
- `simulator_service/live.py`: the writer (`open`, `write`, `rollback`, `close`) and the start script.
  - `open`: tags from the engine, new tags added and details updated (handles `--upgrade`); `fresh` clears the
    plants' time series;
  - `write`: one transaction per block (an hour of plant time while backfilling, a scan when live): points, snapshot,
    journal, and `runs.end_ts` from `now_ms`, so live sessions follow it;
  - `rollback`: really deletes points, snapshot and journal after the time, so a restart leaves no duplicates;
  - no time shift (real UTC), unlike batch runs.
- Read API: a trend up to the clock is archived points plus the snapshot value when the snapshot is not after the clock.
- Tests: the writer driven directly (CI) and a real 1-day `LiveSite` run with it (local only, like the slice tests).

### PR 2. Inbox over approvals

- An inbox (`pending`, `mark`, `handled_after`) over approvals, passed to `LiveSite`: approved setpoint, mode and
  output proposals are pending; `mark` sets `applied` with `applied_at` = the plant time it was handled, or
  `rejected` with the reason (shown in the app).
- Proposals for tags the pack lists as not settable are refused when proposed.
- Web: approvals inbox shows submitted, applied or rejected.

### PR 3. Live analytics

- Explanations use `ts_journal` when present (operator actions with the real user; approved changes as the approver);
  batch runs keep the SP and MODE inference.
- The normal-event mechanisms of decision 4, with the pack settings.
- Incremental runs every 10 minutes on data since the last watermark, with each detector's lookback. Open alerts and
  cases are extended, not duplicated. Remaining life is still estimated once, when a case opens.
- Baselines learned from the first 7 quiet days. A monthly refresh from the last 30 days excludes times with alerts
  or cases, and each baseline is a versioned record with provenance.

### PR 4. Operations

- TimescaleDB:
  - compress chunks older than 7 days;
  - an hourly continuous aggregate;
  - raw data kept 12 months (the retention policy is set only in the live database).
- Plant agents: unattended triage of new cases under the approved $3 a day plant budget (`llm_budget` job `plant`),
  separate from the $2 per user chat cap.
- Docker Compose:
  - a `simulator` service (image from the pinned releases plus PlantMind's writer and inbox, output folder on its
    own volume, `--upgrade` after a simulator upgrade; the server needs read access to ProcessSimulator to build it);
  - the analytics scheduler.
- PLAN.md (part 5) updated alongside.

## Open questions

- Where live runs first: on this Mac (Docker Compose) until the flow works, then a server. I assume the Mac.
- Analytics every 10 minutes (a setting).
