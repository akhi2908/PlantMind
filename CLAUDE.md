# PlantMind

Agent environment for industrial plants. AI agents run a simulated plant using realistic time series, synthetic documents, a knowledge graph and an analytics layer, behind a web login.

**Read `docs/PLAN.md` before starting any task.** It is the source of truth for architecture, scope and build order.

## Related repos (read-only)

- `../ProcessSimulator` is a monorepo with the existing simulators: `PlantSimCore` (package `plantsim`, the shared core and the `Unit` interface), `AmmoniaSim` (`ammsim`) and `UreaSim` (`ureasim`). Fault injection, instrument realism, ammonia-to-urea coupling, the site historian and answer keys are already built there.
- Read `../ProcessSimulator/AGENTS.md` first: it defines the data contract (run folder, `tags.csv`, `historian.parquet`, and `key/answer_key.json`, which PlantMind never reads) and the `Historian` client. Build on that contract; do not invent a parallel one.
- Never edit ProcessSimulator from this repo. If something is missing there (e.g. live mode), stop and note it in `docs/DECISIONS.md` as an upstream request.
- Install during development: `pip install -e ../ProcessSimulator/PlantSimCore -e ../ProcessSimulator/AmmoniaSim -e ../ProcessSimulator/UreaSim`. Pin release tags (`plantsim-vX.Y.Z`, `ammsim-vX.Y.Z`, `ureasim-vX.Y.Z`) for Docker builds.
- **PlantMind never reads `key/`.** No code in this repo (and no agent) reads answer keys or scenario YAML files, and agents never see simulator source. PlantMind does not write scenarios either: it consumes run folders generated in ProcessSimulator and treats them as real plant data. Alerts come only from real analytics on the data. The adapter must not load `key/`.
- **Demo only.** There is no evaluation mode; detection quality is judged by eye.

## Non-negotiable design rules

1. **Process-agnostic core.** Core code (`shared/`, `knowledge/`, `analytics/`, `agents/`, `web/`) knows only generic concepts: site, plant, unit, equipment, component, tag, event, document. No process names (e.g. "urea reactor", "reformer", "separator") anywhere in core code. A process name in core code is a bug.
2. **Process specifics live in plant packs** under `packs/<process>/` (first pack: `packs/ammonia_urea/`): registry, failure modes with detection signatures, KPIs, lab tests, document templates, prompts, economics. Packs are config and data, not core code.
3. **Simulators sit behind adapters** in `simulator_service/adapters/`. The first adapter wraps `plantsim.unit.Unit`, run folders and the `Historian` client, so it covers every ProcessSimulator unit. Do not reimplement instruments, faults or coupling.
4. **Shared schema first.** All services use the models in `shared/schema`. Do not define parallel models elsewhere.
5. **Provenance on every write.** Every record written to the graph goes through `shared/provenance.py` and carries a source (sensor, simulator, analytic, agent, human) and a confidence.
6. **Services talk only through the data layer or the agent API**, never directly to each other.
7. **The graph sits behind one interface** in `knowledge/graph.py` (Postgres node and edge tables; NetworkX only as a read-only snapshot for algorithms), so the backend can be swapped without touching callers.
8. **Agent proposals** (work orders, setpoint and schedule changes) go through `agents/approvals.py` and need human sign-off. Findings and cases need no approval. In a live database an approved setpoint, mode or output change becomes a plant command that the live simulator applies at its next scan (never written to the time series by PlantMind); with batch data it is logged only.

9. **The onboarding agent only drafts.** `onboarding/` proposes `registry.yaml` for human review; it never writes to the graph, and nothing enters the pack without review and the validator passing.

## Shared contracts (lock these before parallel work)

1. Core schema (`shared/schema`), including node IDs `<type>:<plant>:<local id>` (e.g. `tag:AMM:PI-501`); hierarchy lives in edges, not IDs
2. Provenance format (`shared/provenance.py`)
3. Plant pack format (`packs/`)
4. Simulator adapter interface (`simulator_service/adapters/base.py`), aligned to ProcessSimulator's data contract
5. Data layer contracts: time series table layout, per-session `plant_clock` and the clock-capped read API, `session_id` scoping, chunk-to-node linking, agent tool signatures

**Never read around the clock.** All time-series and alert reads go through the data layer's read API, which never returns data after the session's `plant_clock`. Direct SQL on the hypertable that skips the cap lets analytics and agents see the future. Detectors use only past data.

**Sessions (contracts-v2).** Each user session has its own clock, `live` (follows the data's latest time, the default) or `replay` (the time machine: rewind, play, speed), never past the data's latest time. Plant records written by agents (cases, work orders, proposals, approvals) are shared, like time series, registry, documents and analytics alerts, and appear in each session as of its clock. Only chat history (`chat_messages`), a visitor's private notes and records an agent writes inside one visitor's conversation carry a `session_id`.

Only one session changes a shared contract at a time. Other branches rebase after. Contracts are drafted in the thin slice (build order step 0) and locked only after it is done.

## How to work

- Work one milestone at a time. Each milestone has done criteria and tests; keep going until all tests pass, then stop and summarise what changed.
- If a decision isn't covered by `docs/PLAN.md` or this file, pick the simplest option that keeps the core process-agnostic, note it in `docs/DECISIONS.md`, and carry on.
- Before finishing a milestone, check core folders for process-specific names. A test scans core folders for names taken from the pack and must pass.

## Stack

Python 3.12+, Pydantic, FastAPI, Postgres with TimescaleDB and pgvector (graph in Postgres tables), NetworkX (read-only snapshots), Next.js front end, Docker Compose. LLM: Claude via the Anthropic Python SDK; agents on `claude-opus-5-5`, loop run in our agent service (tool runner, not Managed Agents); docgen via the Message Batches API. Auth via Clerk (roles `visitor` and `approver` in user public metadata).

## Simulator upgrades

The pack pins simulator releases in `pack.yaml` (`simulator:`) and keeps a snapshot of each plant's `tags.csv` in `tests/fixtures/simulator/<release>/`. To upgrade: new releases tagged in ProcessSimulator, demo runs regenerated there, update `simulator:` and the snapshots, run `tests/test_simulator_contract.py` and the validator, apply tag renames or additions across registry, failure modes, KPIs and documents, rebuild the site and run the full suite with the runs present, then merge. See DECISIONS.md, 2026-12-07.

## Commands

See `README.md`. Tests: `docker compose up -d db && .venv/bin/python -m pytest -q` (set `PLANTMIND_AMM_RUN` to a ProcessSimulator run folder for the slice tests). Validate a pack: `python -m shared.packs validate packs/<pack>`.
