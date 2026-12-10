# PlantMind: recommended changes

From AJ, 7 Dec 2026. One list of everything recommended for PlantMind after Phase 1 (tracks A, B and C merged, `contracts-v1.2`) and ProcessSimulator's live-mode release (`plantsim-v0.4.0`, `ammsim-v0.3.0`, `ureasim-v0.2.0`). It replaces the earlier notes `live-plant.md` and `simulator-live-mode.md`.

ProcessSimulator's guide for consumers, `../ProcessSimulator/docs/live-mode.md`, is the contract for live data: read it before parts 2 and 4.

How to work through this: do part 1 as one PR now. For part 2, write the decision and the contract change for my review before any code. Fold part 3 into tracks D, E and F. Part 4 follows the part 2 decision. Record every decision in `docs/DECISIONS.md`.

---

## Part 1. Upgrade to the new simulator release (do now, one PR)

The demo runs in `../ProcessSimulator/*/runs/demo` have been regenerated with the new releases.

1. **New tag `UREA:FI-105`** (NH3 export to ships, UreaSim ADR 0014; UreaSim now has 67 tags).
   - Add it to T-100 in `packs/ammonia_urea/registry/UREA.yaml`, beside FI-104 and LI-100. The validator must pass against the new urea run.
   - Update the urea documents that list T-100's instruments: the P&ID (`UREA-PID-001`), the storage tank manual and `SOP-NH3-SUPPLY`. Describe shipments as normal operation: when storage reaches 80 %, a ship loads 15,000 t at 600 t/h, for about 25 h. Use docgen within its budget, or hand-edit and note it in DECISIONS.md.
   - With no ship loading, FI-105 does **not** read 0: its reading is instrument noise and offset near the bottom of its 0 to 1000 t/h range, averaging about 4.7 t/h in the demo. Anything that keys off "a ship is loading" must use a threshold, for example FI-105 above 100 t/h, not "above 0".
2. **Re-run the tests on the new urea run.**
   - What changed: a different noise realization, and spike artifacts on different tags (they are picked by tag position). Faults are unchanged. The ammonia run is byte-identical.
   - Rebuild the site and run the full suite locally with the runs present.
   - Where an expected window or alert count moved (for example the urea alerts at days 14.5 to 14.8, or data-quality alert counts), adjust it and say why in the commit message. If behaviour really changed, flag it to me instead of loosening the test.
3. **Pin the simulator.** PlantMind reads run files, not simulator code, so:
   - record the expected releases in `pack.yaml` (a `simulator:` section with the three tags);
   - commit a snapshot of each plant's `tags.csv` from those runs under `tests/fixtures/simulator/<release>/`;
   - add a contract test that runs in CI: every tag in the registry, failure modes and KPIs is in the snapshot; every snapshot tag is owned in the registry; the snapshot has the columns the adapter reads;
   - add a local test, skipped when the runs are absent (as in CI), that the real runs' `tags.csv` matches the snapshot;
   - record the upgrade procedure in DECISIONS.md and CLAUDE.md: new release, regenerate the runs, refresh the snapshot, run the contract test and validator, apply any tag renames, merge.

---

## Part 2. Decide: the live plant and sessions (contract change, before tracks D and E)

**Proposal.** The demo becomes one always-running plant: ProcessSimulator's live mode, with 6 months of history from the first start, random faults, and setpoint changes accepted while running. A visitor sees the plant as it is today; coming back days later, they see what happened and what the agents did.

**Recommended middle way.** The simulator's guide says per-session clocks may replay any past time but never pass the store's `now`. So:

- **Default view is live:** a visitor's clock follows `now`.
- **Sessions stay as a time machine:** a visitor may rewind to replay a past fault (the showcase replay), but never past `now`.
- **Plant records are shared:** agents work unattended on the live plant, so their cases, work orders and proposals are shared records. Keep `session_id` for chat history and a visitor's private notes.
- **Approvals:** setpoint changes and costly work orders need an approver who is not a visitor (AJ or the team), and a rule for proposals nobody approves. With live mode, approved setpoints are really applied (part 4), which ends "agents are advisory until live mode".

**Contract change (v1.3 or v2).**
- `plant_clock` gains a "follow now" mode, capped at the data's latest time.
- Agent records become shared, with `session_id` only on chat and private records.
- Ingest gains a live path beside `open_run` (part 4).

**This changes or replaces these decisions:** "Per-user sessions for self-serve", "Time series in TimescaleDB with a demo clock" (no time shift for live data), "Agents are advisory until live mode", and the "Upstream requests" list (live mode, multi-year runs and fault generation are now all built).

**Open questions for me:** Is one shared plant visible to every customer acceptable, or does each customer need their own? Can visitors only watch, or may they ask agents questions and propose actions?

---

## Part 3. Gaps to fold into tracks D, E and F

1. **`find_alerts` predates `contracts-v1.1`.** Add `category`, `explanation` and the `explained_by` targets to its output. Without them the agent can't tell an operator-caused or upstream-caused alert from a real one, and moment 4 (cross-plant) fails on the agent side. This is track D's first task.
2. **Wrap `knowledge/search.py` as the `search_documents` tool** (track D), so investigations can cite manuals and SOPs.
3. **Analytics tuning belongs in the pack.** Detector settings (baseline window, `z_on`, `z_off`, sustain, clear-after, case threshold and window) live in core code. Add an optional `analytics` section to `pack.yaml`, per plant, with today's values as defaults, and a test that a pack can override each value. The same section should hold "known operating state" rules (part 4, item 5), so plant-specific behaviour stays out of core code.
4. **Watch the "still in force" rule.** It can hide a real fault on equipment whose setpoint was changed and left changed. Add a test case for it, and decide whether it should expire after a set time.
5. **Event-driven documents (track F):** write work orders and shift logs as events happen, including over the live backfill, rather than from a finished 30-day run. That also gives the investigation moment real past work orders to cite.

---

## Part 4. Live integration (after the part 2 decision)

1. **Live adapter (contract 4).** Live mode has no run folder. Implement ProcessSimulator's writer interface in PlantMind (`open`, `write`, `rollback`, `close`; reference `SQLiteWriter` in `plantsim/live.py`) to write straight into TimescaleDB: `ts_points` from points, `ts_tags` from tags, the clock from `now_ms`.
   - `rollback` must really delete, or simulator restarts leave duplicates.
   - `open(fresh=False)` must add new tags and update tag details: a simulator upgrade can add tags.
   - Alternatively, load a finished store (`site.sqlite`) in chunks up to `meta.now`.
   - Keep `open_run` for batch runs and tests.
2. **Live data details.**
   - Tags arrive prefixed (`AMM:PI-501`, the same as `series_key`), and the store's `tags` table includes `instrument_class`. Read the tag list from the store, not a fixed copy.
   - Timestamps are real UTC: no time shift for live data. Keep the shift for batch demo runs.
   - The latest value of each tag sits in a snapshot until it is archived one scan later: a trend up to now is the archived points plus the snapshot.
3. **Inbox over approvals.** Implement the simulator's inbox (`pending`, `mark`, `handled_after`) over PlantMind's approvals, so an approved setpoint, mode or output change is applied at the next scan. `UREA:FIC-102.SP` is reset by a cascade every scan, so proposals must not target it.
4. **Journal for operator events.** The journal records every setpoint, mode and output change with the user who made it: the simulated shift as `operator`, approved changes as the approving user or agent. Use it for "expected response" explanations instead of inferring events from SP and MODE tags.
5. **Normal events must not raise alerts.** These are behaviours of this pack's plants, so describe them in the pack (part 3, item 3), not in core code:
   - **NH3 shipments:** about monthly, FI-105 rises to about 600 t/h for about 25 h and LI-100 drops (a sawtooth). Not in the journal. Treat FI-105 above a threshold (part 1) as a known operating state that explains changes on LI-100 and FI-105.
   - **Transmitter recalibration every 60 days:** each tag gets a small step as its drift is removed, staggered across tags. Not journalled. Don't flag steps under about 1.5 % of span on PVs and indicators.
   - **Simulator upgrade seams:** controlled values may step by a few % of span and settle within minutes. The journal marks each seam with tag `SITE`, user `system`. Skip the minutes after it.
6. **Incremental analytics.** Today analytics run once over a whole run. Run them on new data on a schedule, keeping the causal rules. Remaining life stays estimated once, when a case opens.
7. **Baselines.** The first 7 days of live history are quiet, so learning the baseline from the start still works. But a baseline learned once goes stale over months: plan a periodic refresh from recent fault-free data.
8. **Volume and retention.** About 110,000 points a day for both plants (129 tags). In TimescaleDB, compress chunks older than a week. Keep raw data for 12 months and hourly averages beyond that (continuous aggregates plus a retention policy).
9. **Cost.** Agents running around the clock need a daily LLM budget for the plant, not per user.
10. **Deployment.** Live mode builds its 6-month history once, in about 12 minutes, and keeps it across restarts and upgrades (`--upgrade`). Run it on the server with its output folder on a persistent disk. Never ingest `key/` or `state/`. The inbox is safe to share.

---

## Part 5. Plan hygiene

Bring `docs/PLAN.md` in line with the decisions:
- Architecture item 3 says analytics write "alerts, cases and findings"; say which cases analytics open, and that agents open their own.
- Step 2 still promises a five-year horizon; replace it with live mode (6-month backfill, then indefinite).
- Step 7 says the analytics worker runs on a schedule; today it runs once per run, and with live mode it becomes incremental (part 4, item 6).
- The demo run section and the upstream requests list should reflect live mode as built.

---

## Order of work

1. Part 1, one PR.
2. Part 2: decision and contract proposal for my review; then the contract change.
3. Tracks D, E and F with part 3 folded in, on batch data with the new clock mode.
4. Part 4: live adapter and inbox, then incremental analytics with the normal-event rules, then retention.
5. Part 5 alongside.
