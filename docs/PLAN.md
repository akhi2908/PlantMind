# PlantMind: Agent Environment Plan

PlantMind is a separate project (repo `plantmind`) built on top of the existing AmmoniaSim and UreaSim simulators: a realistic plant data layer, a knowledge graph, an analytics layer, and AI agents that run the plant, all behind a web login so it feels like a real product.

> **Current direction (2026-12-16):** the live profile is the product and batch loads are test fixtures; the web app has no guided tour or time machine. Where this plan describes demo clocks, time controls or the guided checklist, `docs/DECISIONS.md` ("Live-only ops; batch loads are test fixtures") takes precedence.

## Goals and scope

- Show Baker Hughes customers how agents would run a plant in the future, on simulated but realistic data.
- The simulators already exist in one monorepo, ProcessSimulator (github.com/akhi2908/ProcessSimulator): PlantSimCore (package plantsim), AmmoniaSim (ammsim) and UreaSim (ureasim). Keep this project in its own repo and consume those packages, pinned to release tags, without merging code into ProcessSimulator.
- Example plant: an integrated ammonia and urea complex. The ammonia plant feeds ammonia and CO2 to the urea plant, so both are simulated, stored and managed together. Do not add other plant types yet.
- Realism bar: a plant engineer looking at trends and documents should find them believable.
- **Demo done criteria** (decided, see `docs/DECISIONS.md`). Customers use the demo **self-serve**: they log in and explore alone, so every moment below must work without a presenter:
  1. **Early fault detection**: a slowly developing fault raises an alert, with a suggested failure mode and confidence, well before it becomes serious.
  2. **Agent investigation**: asked what's wrong with a piece of equipment, an agent explains using trends, past work orders and the manual, citing each source.
  3. **Propose and approve**: an agent proposes a work order or setpoint change with a reason and cost; the user approves it in the UI and it appears in the graph.
  4. **Cross-plant reasoning**: the ammonia makeup cut shows up in the urea plant, and the agent attributes it to the upstream plant, not to urea equipment.
- **Self-serve sessions** (decided, see `docs/DECISIONS.md`): each login gets its own session with its own demo clock and a private layer for everything agents or the user write (cases, proposals, approvals, chats), tagged with `session_id`. Shared data is built once and read through the session's clock: time series, registry, documents and analytics alerts. Analytics run once over the whole run and are revealed by each clock, so detectors must use only past data. The UI offers time controls (play, speed, jump to next event), a guided checklist of the four moments, and a per-user LLM budget.
- **Demo only, no evaluation mode.** Simulator output is treated as real plant data. PlantMind never reads answer keys, so every alert, case and work order follows from what the analytics actually detect.

## What ProcessSimulator already provides

About half of Steps 1 to 4 is already built in ProcessSimulator (pinned in the pack: plantsim-v0.4.0, ammsim-v0.3.0, ureasim-v0.2.0). This project reuses it and builds only the gaps.

| Plan item | Already in ProcessSimulator | Gap this project fills |
| --- | --- | --- |
| Process-agnostic core | PlantSimCore: one `Unit` interface every simulator implements; units are plug-ins | Extend the same idea above the simulator: graph, analytics, agents, packs |
| Tag list | `tags.csv` per run: units, ranges, instrument class, role (PV/SP/OP/MODE/IND), loop, DCS node; ISA naming | Equipment and component layer keyed to tags |
| Realistic time series | Instruments with lag, coloured noise, drift, resolution; analyzers and lab tags with delays; DCS outages, stuck values, spikes; swinging-door compression | Load into TimescaleDB, batch and live (built) |
| Faults and ground truth | 5 faults per unit with ramps, root cause and evidence tags; operator-action distractors; `key/answer_key.json` | Pack failure modes with detection signatures; faults found by analytics, never read from `key/` |
| Ammonia-urea coupling | AmmoniaSim streams feed UreaSim each minute (CO2 and NH3) | None |
| Data store and access | Site historian (SQLite) with prefixed tags (`AMM:`, `UREA:`); `Historian` Python client; operator events | Load runs into TimescaleDB with a demo clock that caps every read (decided, see below) |
| Documents | `PROCESS_DESCRIPTION.md` generated per unit; P&ID and DCS layouts in each unit's `app/` | Manuals, SOPs, work orders, logs, inspections, business data |
| Viewers | Streamlit site viewer with P&ID, DCS and trends | Product web front end with login and agents |

**Scope today:** AmmoniaSim models the synthesis loop only (62 tags: recycle compressor, three-bed quench converter, heat recovery, water cooler, separator, purge). UreaSim models the CO2-stripping urea plant (66 tags: CO2 compressor, NH3 storage, HP stripper, carbamate condenser, reactor, LP recirculation, vacuum evaporator). The ammonia front end (reformer, shift, CO2 removal) and urea granulation are not modelled yet.

**Rules carried over from ProcessSimulator:**

- **PlantMind never reads `key/`.** No PlantMind code or agent reads answer keys or scenario files, and agents never see simulator source. The adapter does not load `key/`.
- **PlantMind does not write scenarios.** Faults are scripted per scenario in ProcessSimulator. PlantMind consumes the resulting run folders as if they were real plant data. Changing the demo story means generating a new run upstream.

**Live mode (built in ProcessSimulator, integrated here; see `docs/DECISIONS.md` 2026-12-09).** The live site builds 6 months of history on its first start, then runs in real time indefinitely, with random faults, operator actions and data artifacts, and accepts setpoint, mode and output changes. ProcessSimulator's engine runs in its own container and writes into PlantMind's database through PlantMind's writer; approved changes reach it through PlantMind's inbox. Batch runs (30-day demos, replayed with a time shift) remain for tests and the scripted demo.

**Not used from the ProcessSimulator roadmap:** the MCP server over `Historian` (PlantMind reads TimescaleDB through its own clock-capped API, so it can't serve PlantMind's agents) and `plantsim score` (there is no evaluation mode).

## Architecture at a glance

Four layers, bottom to top:

1. **Simulator**: ProcessSimulator (PlantSimCore with the AmmoniaSim and UreaSim units) produces process data, operator events and a hidden answer key.
2. **Data layer**: time series store, knowledge graph, and vector store for document text.
3. **Analytics layer**: anomaly detection, strategy and other models. Runs separately from agents to keep agent cost low. Writes alerts back into the knowledge graph, and opens a case when unexplained alerts match a failure mode's signature confidently enough. Agents open their own cases (e.g. a fault no signature covers) and write findings.
4. **Agents**: work on top of the data and analytics to give insights and automate actions. There is no separate SaaS app per function (no standalone health or sustainability app).

Every record written to the graph carries provenance (sensor, simulator, analytic, agent, human) and a confidence value, so agents can tell confirmed facts from model guesses and every action is auditable.

## Design principle: process-agnostic core

Ammonia and urea are only the first example. The platform must work for any process, such as an FPSO, with no changes to core code.

- **Generic core.** The data layer, knowledge graph, analytics framework, agent tools and UI know only generic concepts: site, plant, unit, equipment, component, tag, event, document. No ammonia-specific names or logic in core code.
- **Standard asset model.** Base equipment classes and failure modes on an industry standard such as ISO 14224 or CFIHOS, so compressors, pumps, separators and exchangers are defined once and reused across processes.
- **Plant packs.** Everything process-specific lives in a plant pack: asset registry, equipment classes in use, failure modes with detection signatures, KPIs, lab tests, document templates, prompts and economics. Packs are configuration and data, not core code. The first pack is ammonia-urea.
- **Simulator adapters.** Each simulator is reached through one adapter interface. ProcessSimulator already gives every unit the same `plantsim.unit.Unit` interface, so one adapter covers AmmoniaSim, UreaSim and any future unit. A simulator from elsewhere would need only a new adapter.
- **Agents get domain knowledge from the graph and the pack.** No process details hard-coded in agent prompts or tools.
- **No second pack for now** (decided, see `docs/DECISIONS.md`). Process-agnosticism is guarded by a test that scans core folders for names used in the pack (equipment, unit and failure-mode names from `registry.yaml` and the failure-mode files) and fails on any match. When a second pack is added later, any core change it needs is a bug.

**Where the line sits:** the core owns the kinds of things and runs everything; the pack owns what is in the plant, what it means and what can go wrong. The core reads a pack only through defined interfaces (load registry, read KPI definitions, list failure modes). Any process name in core code, such as "urea reactor" or "separator", is a leak.

**Example, failure modes:** the core defines the failure mode schema (symptoms, affected tags, detection method, severity) and the generic failures from the standard asset model, such as bearing wear or seal leakage on any compressor or pump. The pack adds process-specific failures, such as catalyst decay or urea stripper corrosion, and maps every failure mode to the actual tags and thresholds in that plant. These mappings are the signatures the analytics match alerts against to suggest a failure mode. Writing them may draw on the simulator's `FAULTS` tables (generic root causes and evidence tags per fault type, like an FMEA), never on a run's answer key.

Add to the code structure: a `packs/` folder (one subfolder per process, starting with `ammonia_urea/`) and a `simulator_service/adapters/` folder.

## Step 1: Asset backbone

- The registry is a hand-written file in the pack (`packs/ammonia_urea/registry.yaml`): equipment with an ISO 14224 class, components, and each tag assigned to its equipment. Tags and loops exist upstream in `tags.csv`; equipment exists only as drawing labels in `app/pid.py`, and components and attributes (class, criticality, install date) not at all, so this layer must be curated by hand (decided, see `docs/DECISIONS.md`).
- A draft generator in the adapter reads `tags.csv` and the equipment labels and tag positions in `pid.py`, and writes a structured starting point. It runs once, not on every build.
- **Onboarding agent** (`onboarding/`, decided, see `docs/DECISIONS.md`): an LLM agent, run offline, that turns that starting point plus source documents (tag descriptions, `PROCESS_DESCRIPTION.md`, later messy legacy documents) into a draft `registry.yaml`: equipment, ISO 14224 classes, components and tag assignments. Every proposed item carries the sources it was based on and a confidence. A human reviews the draft, the validator checks it, and only then is it committed to the pack. The onboarding agent never writes to the graph directly. It is process-agnostic: it knows only the registry schema, never a specific process. Later it can be shown in the demo as "how a new plant gets onboarded".
- A core validator, run as a test, checks that every tag in `tags.csv` is assigned to exactly one piece of equipment, that the registry has no tags the simulator doesn't produce, and that IDs are unique.
- `knowledge/ingest/` loads the registry into the graph. The ID format is defined in `shared/schema`.
- This is the single source of truth. Every document, event and time series links to it by ID.
- Hierarchy: site, plant (ammonia, urea), unit, equipment, component, tag. Ammonia units modelled today: makeup gas, recycle compression, converter, heat recovery and cooling, separation and purge. Urea units: CO2 compression, NH3 storage, HP synthesis (stripper, carbamate condenser, reactor), LP recirculation, evaporation. Add front-end and granulation units when ProcessSimulator models them.

## Step 2: Realistic time series

Most of this already exists in PlantSimCore's instruments and artifacts (see above). Do not re-implement it here. Live mode, built in ProcessSimulator, provides the long horizon and a fault generator: 6 months of history on its first start, then real time indefinitely, with faults, operator actions and artifacts at random. It also has normal events that must not raise alerts: NH3 shipments, transmitter recalibration every 60 days and upgrade seams. These are described in the pack.

- Sensor noise, drift, stuck values, dropouts and occasional bad quality flags.
- Slow, coupled dynamics: an upset in one unit shows up downstream minutes later, including across plants: an ammonia plant upset cuts ammonia and CO2 feed to the urea plant.
- Faults that develop gradually, not step changes.
- A horizon of months to years (live mode) to support maintenance and strategy decisions.

## Step 3: Synthetic documents and records

Documents fall into two groups:

- **Static documents** (P&IDs, manuals, SOPs, business data) need only the asset backbone and can be built any time after it.
- **Event-driven records** (work orders, shift logs, alarm logs, inspections) follow from the time series and from the alerts the analytics layer writes to the graph, so they come after Step 4. Docgen never reads `key/`.

The causal chain: simulator data → analytics → alert (with suggested failure mode and confidence) → case → work order → finding. A false alarm becomes a work order closed as "no fault found"; a wrong suggested failure mode becomes a technician finding something different; a missed fault gets no work order. A work order closes after its detector sees the signal return to normal.

- **P&IDs**: start from the existing P&ID layouts in each unit's `app/pid.py`, export them as a structured graph, and enrich with equipment from the registry. Tags must match the simulator exactly. Use each unit's `PROCESS_DESCRIPTION.md` as the seed for manuals.
- **Equipment manuals and SOPs**: written by an LLM per equipment class.
- **Work orders**: created from analytics alerts and cases in the graph, with messy technician-style notes and some typos.
- **Shift logs and operator handover notes**: built from operator events (`Historian.events()`) and observable symptoms in the time series only, never causes.
- **Alarm and event logs**: from limit crossings in the time series and operator events.
- **Lab samples**: catalyst activity and ammonia purity for the ammonia plant; urea nitrogen content, biuret and moisture for the urea plant.
- **Inspection and vibration reports** for rotating equipment such as the recycle and CO2 compressors, plus corrosion inspections for urea high-pressure equipment.
- **Business data**: spare parts inventory, maintenance budgets, natural gas price, and ammonia and urea product prices.
- **Deliberate inconsistencies**: e.g. an outdated manual revision, so agents must handle conflicting sources.

## Step 4: Analytics layer

All analytics are real algorithms running on the simulated data. Nothing reads the answer key.

- **Detection**: e.g. isolation forest, threshold and trend rules, control-loop checks (e.g. stiction), data-quality checks (stuck values, outages, spikes).
- **Failure-mode matching**: compare an alert's abnormal tags against the pack's failure-mode signatures and suggest the best match with a confidence. Every alert carries a suggested failure mode.
- **Remaining life**: a basic remaining-life model.
- **Strategy** (e.g. what to replace at the next turnaround): rules or simple models on the alert and work-order history, or an LLM reasoning over it.
- Subtle faults (e.g. ones visible only in lab tags) may be caught late or missed. That is acceptable; tune detectors against the demo run's trends where the demo needs a fault to show.
- All analytics outputs (alerts with explanations and suggested failure modes, cases with remaining life) are written into the knowledge graph.
- **Batch and live:** on a batch run, analytics run once over the whole run (detection is causal, so it equals running live). On a live database, `analytics.live` runs every 10 minutes: it re-detects the current baseline segment and updates records in place. Baselines are versioned: the first is learned from the first 7 days, then a new one every 30 days from recent fault-free data.

## Step 5: Knowledge graph design

**Rule of thumb:** if you connect or reason across it, it is a node. If you read or plot it, store it outside the graph and link to it.

**Node types (about a dozen to start):**

| Node type | Examples | Key properties |
| --- | --- | --- |
| Site | Ammonia-urea complex | name, location |
| Unit | Synthesis loop, heat recovery, CO2 compression, HP synthesis, LP recirculation, evaporation | name, function |
| Equipment | Recycle and CO2 compressors, quench converter, separator, HP stripper, carbamate condenser, urea reactor | class, criticality, install date |
| Component | Bearings, seals, impellers | type, parent equipment |
| Tag | Vibration, temperature, flow | units, limits, pointer to time series |
| Failure mode | Cooler and condenser fouling, valve stiction, transmitter bias, stripper efficiency loss, bearing wear | symptoms, typical causes |
| Document | Manual, SOP, P&ID, inspection report | type, revision, date, author, current or superseded |
| Alert | Anomaly or alarm | timestamp, severity, source, confidence |
| Case | Investigation | status, suspected failure mode |
| Work order | Maintenance job | status, cost, finding, dates |
| Spare part | Bearing set, seal kit | stock level, lead time |
| Role or person | Operator, reliability engineer | role, shift |

**Node IDs (decided, see `docs/DECISIONS.md`):** `<type>:<plant>:<local id>`, defined in `shared/schema`. The hierarchy is stored as `contains` edges, not in the ID, so moving equipment never breaks links.

| Node | ID example | Local part comes from |
| --- | --- | --- |
| Site | `site:demo` | pack |
| Plant | `plant:AMM` | site-historian prefix |
| Unit | `unit:AMM:synthesis` | pack |
| Equipment | `eq:AMM:R-501` | equipment number from the P&ID |
| Component | `comp:AMM:K-201/bearing-de` | equipment ID + part name |
| Tag | `tag:AMM:PI-501` | historian tag name, exactly as stored in TimescaleDB |
| Failure mode | `fm:fouling` (generic), `fm:AMM:catalyst-decay` (pack) | standard / pack |

Records created over time get readable sequential numbers: `alert:ALR-000123`, `case:CASE-000045`, `wo:WO-000123`. Each document revision is its own node (`doc:MAN-K-201@B`), so superseded and current revisions coexist. One plantsim `Unit` (one simulator, e.g. AmmoniaSim) is one PlantMind plant; PlantMind units are groupings defined in the pack.

**Example relationships:** unit contains equipment; equipment has tag; manual describes equipment class; alert fired on tag; alert opened case; case suspects failure mode; case spawned work order; work order used spare part; work order closed with finding.

**Event chain:** alert, then case, then work order, then finding. This history lets agents ask, for example, "last time this alert fired, what was actually wrong?"

**Kept outside the graph:**

- Time series values, in TimescaleDB. The tag node holds a pointer (its tag ID).

**Time series storage (decided, see `docs/DECISIONS.md`):**

- `writer.py` loads a whole run from `historian.parquet` and `tags.csv` into a TimescaleDB hypertable in one go (long format: tag, timestamp, value, quality), with site-historian tag prefixes (`AMM:`, `UREA:`). Nothing streams.
- Timestamps are shifted so the run lines up with the real clock: the demo's "now" is today.
- A `plant_clock` table holds the current demo time, one row per user session (see "Self-serve sessions" below). Each session's clock advances in real time or faster, under the user's time controls.
- Every read goes through one read API in the data layer that never returns data after the clock. It mirrors the `Historian` client's semantics: `latest`, `query` with resampling over good-quality values, and `events` (setpoint and mode changes derived from SP/MODE tags). Analytics therefore run "as of now", and alerts appear as the replay moves forward.
- Full document text and long free-text notes (technician comments, shift logs), chunked and embedded in the vector store. Each chunk is tagged with its document or event ID and the equipment it mentions.

**Size estimate:** about 130 tags today across both plants, a few dozen pieces of equipment, and a few thousand events and documents over a multi-year run: low thousands of nodes. It grows as ProcessSimulator adds units.

**Graph storage (decided, see `docs/DECISIONS.md`):**

- Postgres node and edge tables (`nodes(id, type, props jsonb, source, confidence, created_at)`, `edges(src_id, dst_id, type, props jsonb, source, confidence)`) in the same database as the time series, so every service shares one copy with transactional writes.
- Traversals use joins or recursive queries. For graph algorithms, load a read-only snapshot into NetworkX.
- The interface includes `get_subgraph(node_id, depth, node_types)`, used by agents and by the web UI's graph view (e.g. Cytoscape.js or React Flow, showing neighbourhoods rather than the whole graph).
- A dedicated graph database (e.g. Kùzu) remains possible later behind the same interface.

## Step 6: Plant functions and agents

**Demo-first roster (decided, see `docs/DECISIONS.md` 2026-12-18):** four agents only — enough for moments 2–4, nothing decorative.

- **Chief engineer**: routes each question, allocates a USD allotment from the daily budget, summarises plant attention. Read-only; never proposes plant actions.
- **Diagnostics**: investigates alerts and deviations (including cross-plant attribution); may `open_case`.
- **Reliability**: asset health and maintenance; proposes work orders; is the unattended live plant worker.
- **Operations**: current plant state; proposes setpoint and schedule changes.

Economics, compliance and a separate supervisor are out of v1 (pack still holds economics *data*). Broader functions (sustainability, energy, turnarounds, lab, supply chain) stay future work once they have real analytics feeds.

**Agent tools:** wrap the graph, vector store, time series and analytics in a small tool set, e.g. get tag history, find work orders for an asset, get the procedure for a task, search documents, run an analytic. Agents call validated analytics as tools rather than re-doing that work. Tools are plain functions in the agent service, with input and output schemas in the shared contracts; agents pass them to the LLM directly, with no MCP layer. An MCP wrapper can be added later if outside clients need access, reusing the same schemas (decided, see `docs/DECISIONS.md`).

**What agents may do (decided, see `docs/DECISIONS.md`):**

- **No approval needed:** write findings and open cases (stamped `source=agent` with a confidence).
- **Proposals, approved by a human in the UI via `approvals.py`:** work orders, setpoint changes, schedule changes.
- An approved work order becomes real in the graph. In a live database, an approved setpoint, mode or output change goes to the simulator's inbox, and the proposal shows whether the plant applied it or why it refused it. With batch data it is logged only.
- Unattended plant agents (live): the reliability agent reviews each case analytics open and may propose a work order, under a plant budget of $3 a day, with allotments from the chief.
- **Cost:** `$2` chat / user / day and `$3` plant / day; every run gets a chief allotment; the spend ledger stores tokens and agent; Explore has a Usage page.
- **Provenance in the UI:** every agent-written record shows which agent wrote it (`actor=agent:<name>`).

## Step 7: Deployment as a web product

Five pieces, each a Docker container, run together on one cloud server to start:

1. **Simulator service**: for batch, loads ProcessSimulator runs into the store; for live, runs ProcessSimulator's live engine in its own container with PlantMind's writer and inbox. Each session's clock is computed when read (live or replay).
2. **Data layer**: Postgres with TimescaleDB for time series and pgvector for document search, with the graph alongside. A separate vector database (Qdrant or Chroma) is an option.
3. **Analytics worker**: on a live database, runs detection every 10 minutes (`analytics.live`) and writes alerts and cases back. A plant-agents worker reviews new cases. Time series are compressed after 7 days and kept raw for 12 months, with hourly means beyond that.
4. **Agent service**: Python FastAPI backend that runs the agent loop itself (Anthropic Messages API with the SDK's tool runner) and calls Claude (decided, see `docs/DECISIONS.md`):
   - Agents use Claude Opus 5.5 (`claude-opus-5-5`) with adaptive thinking and explicit effort (`medium` by default, `high` for investigations), and server-side refusal fallbacks.
   - Prompt caching on the stable prefix (system prompt, tools, pack context); the session clock and the user's question go after the cache breakpoint, never in the system prompt.
   - Per-user chat cap and plant daily cap; the chief allocates a USD allotment per run; the ledger stores tokens and agent for the Usage dashboard.
   - Docgen uses the Message Batches API (50% off), on Opus 5.5 by default; high-volume technician notes may move to a cheaper model later if cost matters.
5. **Web front end**: e.g. Next.js, with dashboards, a plant view and a chat panel to the agents.

- **Login**: Clerk (decided), with roles `visitor` and `approver` in user public metadata.
- **Hosting**: Docker Compose on a single VM, or a managed platform like Render or Railway. Scale out later.

## Code structure

One monorepo with a folder per layer. Each layer runs as its own service. plantsim, ammsim and ureasim are installed from the ProcessSimulator repo (editable installs while developing, release tags for Docker builds), not copied in.

```
plantmind/
├── docker-compose.yml        # runs all services together
├── .env.example              # DB URLs, LLM keys, auth keys
├── shared/                   # common code every service imports
│   ├── schema/               # node/edge types, tag + event models (Pydantic)
│   ├── provenance.py         # source + confidence stamping
│   └── db.py                 # Postgres/Timescale/pgvector connections
├── packs/                    # process-specific config and data
│   └── ammonia_urea/         # registry.yaml (hand-curated), failure modes + signatures, KPIs, templates, economics
├── simulator_service/        # Step 2: drives ProcessSimulator units
│   ├── adapters/             # one adapter over plantsim.unit.Unit + Historian; registry draft generator
│   ├── writer.py             # loads a whole batch run into TimescaleDB, time-shifted
│   ├── live.py               # live mode: the engine's writer and inbox, and its start script
│   └── site.py               # one command per site: batch load, or a live database's registry and documents
├── docgen/                   # Step 3: synthetic documents
│   ├── pid/                  # P&ID graph + renderer
│   ├── manuals/              # LLM-written manuals, SOPs per equipment class
│   ├── records/              # work orders, shift logs, lab, inspections
│   ├── business/             # spares, budgets, prices
│   ├── inconsistencies.py    # outdated revisions, conflicts
│   └── prompts/              # LLM prompt templates
├── knowledge/                # Step 5: graph + vector store
│   ├── graph.py              # Postgres node/edge tables; swappable backend
│   ├── ingest/               # registry (validated), docs, events → nodes + edges
│   ├── chunking.py           # split + embed text into pgvector
│   └── queries.py            # common graph queries
├── analytics/                # Step 4: analytics worker
│   ├── scheduler.py          # runs jobs on a timer
│   ├── anomaly/              # isolation forest etc.
│   ├── rul/                  # remaining-life model
│   ├── matching/             # alert → suggested failure mode via pack signatures
│   ├── strategy/             # rules/models over alert + work-order history
│   └── writeback.py          # alerts, cases → graph
├── onboarding/               # offline onboarding agent: sources → draft registry.yaml for human review
├── agents/                   # Step 6: agent service
│   ├── api.py                # FastAPI endpoints for the front end
│   ├── tools/                # tag history, work orders, doc search, run analytic
│   ├── roster/               # chief, diagnostics, reliability, operations
│   ├── orchestrator.py       # chief allotments + specialist tool loops
│   └── approvals.py          # human approval of proposed work orders and plant changes
├── web/                      # Step 7: Next.js front end
│   ├── app/                  # dashboards, plant view, chat panel
│   └── auth/                 # Auth0 or Clerk setup
└── tests/                    # per layer, plus end-to-end scenarios
```

**Rules for the codebase:**

- All services share the models in `shared/schema`, so the graph, analytics and agents agree on what a tag, alert or work order is.
- Services talk only through the data layer or the agent API, never directly to each other.
- The knowledge graph sits behind one interface in `knowledge/graph.py`, so swapping the Postgres tables for a graph database later does not touch the agents.
- Every write to the graph goes through `provenance.py` so it carries a source and confidence.
- Agent proposals (work orders, setpoint and schedule changes) go through `approvals.py` and need human sign-off.

## Shared contracts to lock first

Draft these in the thin slice (build order step 0), then finalize them before running coding agents in parallel. Every layer depends on them, and if they change mid-build, parallel work will not fit together at merge.

1. **Core schema**: node and edge types, and models for tags, events, alerts, cases, work orders and documents, and the node ID format (`shared/schema`).
2. **Provenance format**: how every record carries its source (sensor, simulator, analytic, agent, human) and confidence (`shared/provenance.py`).
3. **Plant pack format**: folder layout and file formats for registry, failure modes with detection signatures, KPIs, lab tests, templates and economics.
4. **Simulator adapter interface**: a thin wrapper over the existing `plantsim.unit.Unit` interface, run folders and `Historian` client, so one adapter covers every ProcessSimulator unit. Lock it to ProcessSimulator's data contract (AGENTS.md: historian.parquet, tags.csv, the `Historian` client) rather than inventing a new one. The adapter never loads `key/`. One plantsim `Unit` maps to one PlantMind plant, and the adapter applies the site-historian tag prefix.
5. **Data layer contracts**: time series table layout, the per-session `plant_clock` table and the clock-capped read API, `session_id` scoping of agent- and user-written records, how text chunks link to graph nodes, and agent tool signatures (inputs and outputs).

**Parallel workflow once locked:** run three Claude Code sessions at a time, each on its own git worktree and branch (tracks in Build order). Give each milestone clear done criteria and tests, and merge branches as each finishes. Changes to a shared contract go through one session only, then the other branches rebase.

## Build order

Three phases. Phase 0 builds the shared core in one session and proves it with a thin slice; parallel sessions start only after the contracts are locked (decided, see `docs/DECISIONS.md`).

### Phase 0: shared core (one session, in order)

1. **Infrastructure:** Docker Compose with Postgres (TimescaleDB and pgvector), migrations, test setup and CI; a generated AmmoniaSim demo run as a test fixture.
2. **Draft contracts:** `shared/schema` (node and edge types, properties, IDs, `session_id`), `shared/provenance.py`, pack format (`registry.yaml`, failure-mode signatures), adapter interface, data layer (time-series tables, `plant_clock` and the clock-capped read API, `knowledge/graph.py` over Postgres tables, chunk-to-node links, agent tool signatures).
3. **Guard tests:** registry validator, process-name scan of core folders, no reads past the clock.
4. **Thin slice**, ammonia plant only, one fault, no login: registry curated by hand from the adapter's starting point; AmmoniaSim demo run loaded into TimescaleDB; one detector plus a matcher with one failure-mode signature (e.g. cooler fouling) writing an alert and a case to the graph; one agent with three tools (tag history, `get_subgraph`, find alerts); a bare page with a trend chart, an alert list and a chat box. **Done when** during replay the alert appears at about the right time and the agent explains it using the graph and the trends.
5. **Lock the contracts** (git tag `contracts-v1`), revised with what the slice taught.

### Phase 1: parallel, three sessions

| Track | Owns | Needs |
| --- | --- | --- |
| A. Onboarding + pack | `onboarding/`, `packs/ammonia_urea/` (registry for both plants, failure modes, KPIs) | Contracts only |
| B. Data + analytics | `simulator_service/`, `analytics/` (urea and site load, detectors, matching, remaining life, writeback) | Slice registry; A's full registry when it merges |
| C. Static docgen | `docgen/` (P&IDs, manuals, SOPs, business data, inconsistencies) and document ingest | Registry (slice version first) |

### Phase 2: parallel, three sessions

| Track | Owns | Needs |
| --- | --- | --- |
| D. Agents | `agents/` (tools, roster, orchestrator, approvals, budgets) | Alerts from B, documents from C |
| E. Web | `web/` (login, sessions, time controls, guided checklist, graph view, chat) | Read API and agent API; mocks until D merges |
| F. Event-driven docgen | `docgen/records/` (work orders, shift logs, alarm logs, inspections) | Analytics output from B |

### Phase 3: integration (one session)

Run the four demo moments end to end (especially cross-plant), harden for self-serve, deploy.

Status (2026-12-15):
- The four moments pass on the live stack.
- The web app is in a container, and the server overlay with Caddy is written (see DECISIONS.md).
- Deployment is deferred until a provider and domain are chosen (`docs/plans/part5-hosting.md`).

**Rules for parallel work:** each track writes only in its own folders; contract changes go through one session and the others rebase; each track has done criteria and tests and merges as soon as it is green. The upstream requests (live mode, multi-year runs, a fault-schedule generator) were met by ProcessSimulator's live mode, which is integrated in part 4 (`docs/plans/part4-live.md`).
