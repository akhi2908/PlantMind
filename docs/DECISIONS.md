# Decisions

Decisions not fully covered by `PLAN.md`, newest first. Upstream requests to ProcessSimulator are listed at the end.

## 2026-12-04: Static documents (track C)

Small decisions taken while building docgen and document ingest:

- **Inputs.** Docgen reads the pack (registry, failure modes, `docgen/` config and prompts), the run's tag
  dictionary and `PROCESS_DESCRIPTION.md` (agent-facing per ProcessSimulator's data contract), and the HMI layout
  through the adapter's `registry_seed`. Never `key/`, scenarios or analytics output.
- **Commissioning baseline.** SOP and manual normal values come from the first 24 h of the run (good-quality
  median and 5-95 % band), labelled as the commissioning baseline, so documents agree with the trends.
- **Controlled tables come from the pack, not the LLM.** Maintenance intervals are pack config, inserted into the
  manual at a marker. The superseded revision (`doc:AMM:MAN-COMPRESSOR@A`) is the same body with the older
  interval table (bearing inspection 32,000 h vs 16,000 h in rev B) and its own revision history; its text does not
  say it is superseded, only the graph does (`status`, `supersedes` edge).
- **Document ids** are plant-scoped where the document is: `doc:AMM:MAN-<CLASS>@<rev>` (one manual per equipment
  class), `doc:AMM:SOP-<UNIT>@<rev>`, `doc:AMM:AMM-PID-001@A`, `doc:AMM:BUS-SPARES@A`; site-wide business documents
  have no plant (`doc:BUS-BUDGET-2026@A`, `doc:BUS-PRICES@A`).
- **Manifest.** Docgen writes `packs/<pack>/documents/index.yaml` (model in `knowledge/ingest/manifest.py`); ingest
  reads only that and the files it names. Raw LLM bodies are committed (`documents/<PLANT>/raw/`) so assembly can be
  re-run for free.
- **Provenance.** Documents and spare parts are written as `source=human`, `actor=docs:<pack>`, confidence 1: they
  stand for the site's own controlled records. Re-ingest deletes and rewrites everything by that actor.
- **Spare parts** are nodes `part:<PLANT>:<CLASS>-<code>`, one per part type and class, with `fits` edges to the
  matching components (by component type) or else the equipment.
- **Search** (`knowledge/search.py`) fuses vector similarity and Postgres full-text rank (reciprocal rank fusion),
  then keeps only chunks whose document node is visible in the caller's `GraphView`, so search obeys the session
  clock without SQL on `nodes`. Filters: `node_ids`, `doc_types`, `include_superseded`. Hits carry status and
  revision so agents can flag conflicting revisions.
- **Prices** are monthly from 2025-01 for 36 months (covers the demo clock in any load month until end 2027).

## 2026-12-04: Document embeddings and chunk contract (track C)

**Decision.** Text chunks are embedded locally with `BAAI/bge-small-en-v1.5` through `fastembed` (ONNX, no torch,
free at search time): 384 dimensions, cosine distance, HNSW index (migration `002_chunks_embedding.sql`). Chunks
gain a `section` column (heading path, e.g. `Maintenance > Intervals`) so search hits can be cited by section.
Document nodes gain an optional `uri` prop (source file path relative to the repo).

**Consequences.** The model (~130 MB) downloads on first use and should be baked into the Docker image. A different
model means a new migration and re-embedding every chunk.

## 2026-12-04: Running phase 1

**Decision.** Phase 1 runs as three Claude Code sessions the user opens, one per track, each in its own git worktree, branch and database (`plantmind_a/b/c`; tests use `<database>_test`). Briefs are in `docs/tracks/`. Each track owns some contracts and changes them in a small PR that merges first. The user merges PRs. LLM spend for offline jobs goes through `shared.llm_budget` (a ledger and a cap per job): docgen $10, onboarding $5 to start. Prices: Opus 5.5 at $4 / $20 per million tokens, batch half.

## 2026-12-03: Phase 0 implementation choices

Small decisions taken while building phase 0, not covered by the plan:

- **Python 3.12+** (venv on 3.14, like ProcessSimulator; `plantsim` itself requires 3.12).
- **The adapter does not import `plantsim`.** It reads the run-folder files of the data contract (`historian.parquet`, `tags.csv`) and parses the HMI P&ID layout (`app/pid.py`) as text for the registry seed. Importing `plantsim.unit.Unit` (and its numba dependency) waits until live mode needs it.
- **Tag ownership convention in registries:** a temperature, level or analyser PV sits on the equipment where it is measured; flow-loop PVs and every SP/OP/MODE and valve-position tag sit on the control valve. Each tag has exactly one owner (equipment or component).
- **Future-dated properties are masked.** Analytics write each alert and case once for the whole run, including when it clears or closes. The graph view hides `cleared_at`, `closed_at` and `decided_at` (and the status they imply) until the reader's clock passes them.
- **Analytics read with an `as_of` cap** (the run end) and must be causal: a test checks that detector output before a time does not change when later data exists.
- **The embedding model and dimension are deferred** to the docgen track; `chunks.embedding` is an unconstrained `vector` until then.
- **The slice UI is a static page** (`web/slice/index.html`) served by the agent API, because Node isn't installed and the Next.js front end belongs to track E. It is thrown away when track E lands.
- **DB tests use a separate database** (`plantmind_test`) on the same container.
- **Known analytics gap (track B):** operator actions (e.g. a makeup gas rate cut) raise bursts of low-confidence alerts. Track B should cross-check alerts against operator events.

## 2026-12-03: Phased build order

**Decision.** Replace the layer-by-layer build order with phases: phase 0 (one session) builds infrastructure, drafts contracts, adds guard tests, builds the thin slice and locks contracts as `contracts-v1`; phase 1 runs three parallel tracks (onboarding + pack, data + analytics, static docgen); phase 2 runs three more (agents, web, event-driven docgen); phase 3 integrates, hardens and deploys. Each track owns its folders.

## 2026-12-03: Onboarding agent drafts the registry

**Context.** Curating the registry by hand (equipment, classes, components, tag assignments) is the largest manual job, and building an asset model from a plant's documents is valuable to show customers.

**Decision.** An offline, process-agnostic onboarding agent (`onboarding/`) turns the adapter's starting point plus source documents into a draft `registry.yaml`, each item with sources and confidence. A human reviews it, the validator checks it, then it is committed to the pack. It never writes to the graph directly; no agent builds the graph at runtime by extracting from generated documents (docgen already writes those links exactly). Built in build order step 1; the thin slice's registry is curated by hand.

**Consequences.** Less manual curation; the same agent can later be a demo moment, given messy hand-written input documents.

## 2026-12-03: LLM provider, models and agent loop

**Decision.** Claude via the Anthropic Python SDK. Our FastAPI agent service runs the agent loop (Messages API + tool runner), not Managed Agents, because tools, approvals, sessions and budgets all live in our code and database. Agents use `claude-opus-5-5` with adaptive thinking, explicit effort, server-side refusal fallbacks, prompt caching on the stable prefix (clock time after the breakpoint), a `task_budget` per run and a per-user daily cap. Docgen uses the Message Batches API on Opus 5.5 by default.

**Consequences.** We own the loop code. Revisit a cheaper model for high-volume technician notes if docgen cost matters.

## 2026-12-03: Agent tools are plain functions; no MCP for now

**Context.** The plan said to build the upstream MCP server over `Historian` once and share it. PlantMind now reads TimescaleDB through a per-session clock API and a Postgres graph, which that server can't serve.

**Decision.** Agent tools are plain functions in the agent service, with schemas in the shared contracts, passed to the LLM directly. An MCP wrapper may be added later for outside clients, reusing the schemas. The upstream MCP server stays on ProcessSimulator's roadmap and isn't used here.

## 2026-12-03: Per-user sessions for self-serve

**Context.** With one shared plant on a real-time clock, a customer may arrive when nothing is happening, sees other customers' actions, and the story replays once a month.

**Decision.** Each login gets a session with its own `plant_clock` row and a private layer for agent- and user-written records (`session_id`). Time series, registry, documents and analytics alerts are shared, built once and revealed by the session's clock; detectors use only past data. UI has time controls (play, speed, jump to next event), a guided checklist of the four demo moments, and a per-user LLM budget.

**Consequences.** Contracts gain per-session clocks and `session_id` scoping. The thin slice uses one session but includes `session_id` from the start.

## 2026-12-03: Demo done criteria; self-serve

**Decision.** The demo is self-serve (customers log in and explore alone). Done means all four moments work: early fault detection with suggested failure mode; agent investigation citing trends, work orders and manuals; propose-and-approve of a work order or setpoint change; cross-plant attribution of the ammonia makeup cut seen in the urea plant.

**Consequences.** No presenter to steer around weak spots, so robustness and guidance matter. Open: shared plant vs per-user sessions, clock control and LLM cost limits (next decision).

## 2026-12-03: Thin slice before locking contracts

**Context.** The build order built each layer fully before the next, with agents and UI last, so contract mistakes would surface only after parallel work had built on them.

**Decision.** Add build order step 0: one session builds a thin end-to-end slice (ammonia plant, one fault, no login): draft contracts, registry, TimescaleDB load with the demo clock, one detector and matcher, alert and case in the graph, one agent with three tools, a bare UI. Done when the alert appears at about the right time in replay and the agent explains it. Contracts are locked after the slice.

**Consequences.** One extra milestone up front; contracts are tested by real use before parallel sessions start.

## 2026-12-03: No second plant pack for now

**Context.** The plan called for a small second pack early to prove the core is process-agnostic. The only simulators are ammonia and urea; a toy pack from PlantSimCore's `toyunit` or a data-less pack were considered.

**Decision.** No second pack for now. A test scans core folders for names from the pack (equipment, unit and failure-mode names) and fails on a match, alongside the manual check in CLAUDE.md.

**Consequences.** Process-specific assumptions that aren't names (e.g. a hard-coded number of plants or a tag naming convention) can still slip into core unnoticed until a second pack exists. End-to-end tests use the ammonia-urea runs, which take minutes to generate; generate them once and reuse them.

## 2026-12-03: Agents are advisory until live mode

**Context.** Replay data is fixed, so agent actions can't change the trends. Writing approved setpoints into the time series would show a setpoint moving with no process response.

**Decision.** Agents write findings and open cases without approval. Work orders, setpoint changes and schedule changes are proposals that a human approves in the UI via `approvals.py`. Approved work orders become real in the graph; approved setpoint changes are logged only. With live mode they will be sent to the simulator.

**Consequences.** The demo shows recommendation and approval, not closed-loop control. No redesign is needed when live mode arrives.

## 2026-12-03: Node ID format

**Decision.** Node IDs are `<type>:<plant>:<local id>` (e.g. `eq:AMM:R-501`, `tag:AMM:PI-501`, `comp:AMM:K-201/bearing-de`), defined in `shared/schema`. Plant codes are the site-historian prefixes; tag local IDs are the historian tag names as stored in TimescaleDB. Hierarchy is `contains` edges, not part of the ID. Records get readable sequential numbers (`alert:ALR-000123`, `wo:WO-000123`); each document revision is its own node (`doc:MAN-K-201@B`). One plantsim `Unit` = one PlantMind plant; PlantMind units are pack-defined groupings.

**Consequences.** IDs are stable across reloads and readable in documents and agent answers. Moving equipment between units changes only edges.

## 2026-12-03: Registry hand-curated in the pack; `backbone/` dropped

**Context.** The plan had `backbone/build_registry.py` generate `registry.yaml` from `tags.csv`, `FAULTS` and `pid.py`. Upstream, equipment exists only as SVG drawing labels and tag-to-equipment links only as bubble positions; components and equipment attributes don't exist. A full generator isn't possible, and the result is plant-specific.

**Decision.** `packs/ammonia_urea/registry.yaml` is hand-curated (equipment with ISO 14224 class, components, tag-to-equipment links). A draft generator in the adapter produces a first version once. A core validator (a test) checks every simulator tag is assigned exactly once, no unknown tags, unique IDs. `knowledge/ingest/` loads the registry into the graph; the ID format lives in `shared/schema`. `backbone/` is removed.

**Consequences.** Someone must curate the registry by hand, and again when ProcessSimulator adds tags (the validator flags it).

## 2026-12-03: Time series in TimescaleDB with a demo clock

**Context.** ProcessSimulator replays runs into a SQLite store, read through the Python `Historian` client, which caps every read at the replay clock. Keeping SQLite would mean a second database beside Postgres, a shared file across containers and Python-only access.

**Decision.** Load each run whole from `historian.parquet` and `tags.csv` into a TimescaleDB hypertable, with site-historian tag prefixes, timestamps shifted so the demo's "now" is today. A `plant_clock` table holds demo time. All reads go through one read API that never returns data after the clock and mirrors `Historian` semantics (`latest`, `query` with good-quality resampling, `events` from SP/MODE changes).

**Consequences.** One Postgres for time series, graph and vectors; any service and the web UI can query it. PlantMind owns the clock rule: any read that bypasses the API can leak future data. Tag prefixing is reimplemented in the adapter (upstream `_prefixed` is private).

## 2026-12-03: Graph stored in Postgres node and edge tables

**Context.** The plan started with an in-memory NetworkX graph saved to a file. Analytics and agents run in separate containers and both write to the graph; with a file, each holds its own copy, the last save wins and others' writes are lost.

**Decision.** Store the graph in Postgres `nodes` and `edges` tables (with `props jsonb`, `source`, `confidence`) behind `knowledge/graph.py`. NetworkX is used only as a read-only snapshot for graph algorithms. The interface includes `get_subgraph(node_id, depth, node_types)` for agents and the web UI's graph view.

**Consequences.** One shared, transactional copy; provenance is plain columns. Deep graph algorithms need a snapshot. A graph database can replace the tables later without changing callers.

## 2026-12-03: Demo only; PlantMind never reads the answer key

**Context.** The original plan had a simulated-analytics service read `key/answer_key.json` to fake alerts, and docgen build work orders from fault history. Documents and alerts built from the key would leak root causes, and only analytics was allowed to read it, so docgen had no clean source.

**Decision.**
- PlantMind is a customer demo. There is no evaluation mode and `plantsim score` is not used.
- Simulator output is treated as real plant data. No PlantMind code or agent reads `key/` or scenario YAML. The adapter does not load `key/`.
- `analytics/simulated/` is dropped. All alerts come from real analytics on the data. Each alert carries a suggested failure mode and confidence, matched against failure-mode signatures in the pack.
- Pack failure modes may draw on the simulator's `FAULTS` tables (generic causes and evidence tags per fault type), never on a run's answer key.
- PlantMind does not write scenarios. `simulator_service/faults/` and "fault scenarios" in the pack format are dropped. Runs are generated in ProcessSimulator.
- Event-driven records follow a causal chain: data → alert → case → work order → finding. Work orders close when the detector sees the signal return to normal. Shift logs use operator events and observable symptoms only.
- Build order: analytics now comes before event-driven docgen; the data layer comes before ingestion.

**Consequences.** Subtle faults may be detected late or missed; detectors are tuned against the demo run's trends. Strategy outputs need their own logic (rules, models or an LLM over alert and work-order history). Changing which faults the demo shows means generating a new run upstream.

## Upstream requests (ProcessSimulator)

- **Live mode** (ROADMAP option B): plants step in real time and accept setpoint changes. Until then, replay with a time shift (option A).
- **Multi-year horizon**: runs beyond 30 days.
- **Fault-schedule generator** for long runs (today 5 scripted faults per unit per scenario).
