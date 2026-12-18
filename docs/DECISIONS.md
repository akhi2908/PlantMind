# Decisions

Decisions not fully covered by `PLAN.md`, newest first. Upstream requests to ProcessSimulator are listed at the end.

## 2026-12-18: Four modes in the top bar

**Context.** The top bar listed every screen as a peer, and main had just added Usage beside Agents. Explorer and Graph sounded like the same tool. Analytics is the model catalog you review, not a stage of the work queue.

**Decision.** The bar is four modes: Now (`/`, `/plant`), Explore (`/graphs`), Work (`/alerts`, `/cases`, `/work-orders`, `/approvals`), and Knowledge (`/documents`, `/graph`, `/analytics`, including a model edit). URLs stay. Work and Knowledge keep an in-page row. The graph view is labeled Connections. The agent roster and Usage leave the bar; Chat links to both, and the roster still links to Usage. Now keeps its short plant pulse and links to Analytics.

**Supersedes.** The "Explore bar" as a list of every screen in "Attention home and asset hierarchy" (2026-12-16), including the separate Explore Usage tab in "Agents from scratch" (2026-12-18). The Attention canvas, pulse, live clock, model catalog, and usage page stand.

## 2026-12-18: Agents from scratch (demo-first)

**Context.** The product pitch is agents running the plant with human approval. Analytics already feeds alerts and cases. The six-agent roster (economics, compliance, supervisor) burned tokens on thin roles; spend was USD-only in the ledger; agent provenance existed on writes but was uneven in reads and the UI.

**Decision.**
- **Roster (four agents):** `chief` (routes, allocates budget, summarises; read-only), `diagnostics` (`open_case` only), `reliability` (propose work orders; unattended plant worker), `operations` (propose setpoints / schedule). Drop `economics`, `compliance`, and `supervisor` (replaced by `chief`). Pack still holds economics *data*; there is no economics agent in v1.
- **Chief allotments:** every chat or plant run goes through a low-effort chief call that returns `{agent, allotment_usd, reason}` (or answers itself). The specialist may spend only that allotment; daily caps stay `$2` chat / user and `$3` plant. Deterministic rails still win: refuse if remaining &lt; estimate, one `plant_agent_runs` row per analytic case, skip cases older than `MAX_AGE`, max 14 iterations / 120k task tokens.
- **Spend ledger:** `llm_spend` stores token counts, optional `agent` and `session_id`, plus USD. `GET /api/sessions/{sid}/usage` powers a separate Explore **Usage** page (`/usage`). Agents home stays “who is doing what.”
- **Provenance everywhere:** writes keep `from_agent` / `actor=agent:<name>`. Every agent-written list/detail exposes `source` + `actor`. The UI shows a shared agent badge on cases, proposals, work orders, chat answers and Attention cards. Alerts stay `analytic:`.

**Supersedes.** The six-agent roster and supervisor-only routing in "Agents, tools, proposals and budgets" (2026-12-08). Caps and tool contracts from that decision stand. The Explore Usage tab is moved off the top bar by "Four modes in the top bar"; `/usage` stays.

## 2026-12-18: Analytics is the model catalog

**Context.** The Analytics page was a dashboard of surfaces: faults, control loops, data quality, explained alerts, cases, KPIs, the attention map and the graph. The models that actually write alerts were not listed, and their parameters could not be edited there.

**Decision.** `/analytics` lists the detectors that write alert records: baseline deviation, control-loop checks and data-quality checks. Each row shows the name, what it detects, and the key parameters. `/analytics/<model>` edits every scalar parameter. A save writes `var/analytics_overrides/models.json` (gitignored; override with `PLANTMIND_ANALYTICS_OVERRIDES`) and `analytics.config.for_pack` applies it on top of the pack for every plant, so the next analytics run uses it. The pack file stays the committed tuning. The edit is plant configuration, not a proposal, so it does not go through approvals. Explanation and failure-mode matching label alerts and open cases; they do not write the alert, so they are not rows.

## 2026-12-18: Alert detail provenance and analytics edit

**Context.** Alert detail showed a muted ID, a thin history line without source or analytics, and Open / Cleared / All as chips. Operators could not tell whether an event came from an analytic or an agent, or open the detector that raised it.

**Decision.** Alert detail puts the record ID (`ALR-…`) at the top. History and the trend note band show source, start and end, which analytics fired and why, and whether an agent wrote the event. Status filter is one dropdown. `GET`/`PUT /api/sessions/{sid}/analytics/detector` exposes pack analytics scalars for that detector; PUT stores demo overrides under `var/analytics_overrides/` (gitignored). Pack YAML remains the source of truth until a retune is applied upstream; the panel can also propose a retune via chat.

## 2026-12-17: Process symbols and connectors

**Context.** The Attention process layer drew every major as the same rounded block. A unit-to-unit pipe was skipped once any feed touched the plant, so a lone vessel at either end of a line floated. Arrows scaled with the stroke and dwarfed the equipment. With the graph on, the two strokes were a similar weight and blended.

**Decision.** The process layer picks a line symbol from the equipment class: exchanger, compressor, reactor, tank, pump, vessel, valve, or a plain block. Pipes follow feeds, then equipment order inside a unit, then a link between neighbouring units that no feed already joins. Each pipe meets the symbol and ends in a fixed-size arrow. The graph uses the same pairs as a heavier teal stroke with a small disc on the symbol, so the two layers stay distinct. It is still a layout from the hierarchy and feeds, not a certified drawing.

## 2026-12-17: Trend window can be the whole history

**Context.** The tag plot offered five presets, from 6 hours to 30 days, always ending at the plant clock. A longer history, or a start and end the operator chooses, had no control. Alerts were thin ticks from a fixed 14-day fetch, so they disappeared on a longer window.

**Decision.** Presets stay. **All** reads from the session's `sim_start` to the plant clock. A custom start and end (UTC) is sent as `start` and `end` on the existing trend route; the reader still drops anything after the clock. `hours` remains the preset path and stays within 60 days. Alerts for that equipment that overlap the window are drawn on the plot as a kind-coloured band (while the alert is open) and a tick. The list under the plot stays the last 14 days.

**Supersedes.** The "6 h to 30 d" limit in "Live-only ops" for this plot only. The clock cap stands.

Selecting an element in the asset tree lists the open cases and work orders on that element and its children. The tree stays the physical hierarchy. A count on a row is only a pointer to that list.

## 2026-12-16: Attention home and asset hierarchy

**Context.** Live ops removed the tour and the replay controls. The home was still the plant overview: KPIs and equipment tiles, with no ranked Attention and no structured asset browse next to the graph.

**Decision.**
- `/` is the Attention canvas: shell, Explore bar, plant pulse, then layers from back to front — process schematic, criticality heatmap, graph nodes on equipment, Attention cards pinned to equipment. The schematic is laid out from the plant hierarchy and `feeds` edges. It is not a certified drawing.
- One Attention set, weighted by role. Approvers see pending proposals first. Visitors see cases and faults first, and still get one read-only card per pending proposal (it opens Approvals and does not decide). A fault card opens the graph. A quiet plant shows All clear, the pulse, and only softer cards. For a visitor, pending proposals do not block All clear.
- The previous overview moves to `/plant`. That page is an asset tree over the existing containment (site, plant, unit, equipment, component, tag). Tags are attributes and keep their current values. There is no separate enterprise record; the site is the root. Selecting an element focuses the canvas on that subtree (`/?asset=`) and can open the graph on that node. Equipment selection still opens the trend drill-in. Work orders link "Plot tags" into that same detail.
- The live clock is an amber chip in the shell. It shows that plant instant in UTC and in the viewer’s local zone, and still notes when data lags real time. No tour and no replay controls. The batch writer stays for tests.

**Supersedes.** The "No full visual redesign" bullet in "Live-only ops" (below) for the home screen. The live-only rules stand.

## 2026-12-16: Live-only ops; batch loads are test fixtures

**Context.** The live profile now runs end to end: ProcessSimulator's engine writes every scan into `plantmind_live`, and analytics, plant agents, API and web run on it. The guided tour and the replay controls were built for a batch demo and present the plant as a showcase rather than as plant operations.

**Decision.**
- **The live profile is the product.** `docker compose --profile live up -d --build` is the documented way to run PlantMind. Analytics and agents treat the engine's data as real plant data.
- **Batch run loads are test and offline fixtures only.** The thin-slice loader (`simulator_service.writer`, `analytics.run`, ingest) stays for pytest, CI and offline debugging. It is not a second demo.
- **No tour, no time machine in the web app.** The guided tour (`Checklist`) is removed. The clock bar shows live plant time only, with a note when the data lags real time (for example during catch-up after a restart). The web client always uses `mode: "live"` and switches any session it finds in replay back to live. Past data is browsed through the trend windows (6 h to 30 d), which stay capped at the session clock.
- **Replay stays in the backend.** `shared/data/clock.py` and the clock endpoint keep replay, play, speed, seek and jump, because tests use them and they cost nothing. The UI no longer calls them.
- No full visual redesign in this step. The existing screens (plant, alerts, cases, documents, graph, work orders, approvals, chat) are the ops surface.

**Supersedes.** The "Guided tour" item in "Web front end and its API (track E)" (2026-12-08), the tour reason for "Jumping on a live clock" (2026-12-15), and the visitor time machine in "One live plant; sessions become a time machine" (2026-12-07). Clock modes in the data layer are unchanged.

## 2026-12-15: Phase 3 integration on the live stack (deployment deferred)

**Decision.**
- **Web in a container.** `docker/web.Dockerfile` adds a `web` service to the `live` profile, on port 3010. The browser talks only to it; `/api` is rewritten to the `api` service. The Clerk publishable key and the API address are fixed when the image is built; the Clerk secret key is read when it runs.
- **Embedding model in the image.** The app image includes the embedding model (`PLANTMIND_MODEL_CACHE=/opt/models`), so containers never download it at start.
- **Server overlay.** `docker-compose.prod.yml` and `docker/Caddyfile`:
  - Caddy serves `PLANTMIND_DOMAIN` over HTTPS and is the only service with open ports.
  - The Postgres password comes from `.env`.
  - `CLERK_AUTHORIZED_PARTIES` is `https://<domain>`.
  - There is no per-IP rate limit (stock Caddy has none). Invite-only sign-up and the per-user budget bound the cost.
- **Jumping on a live clock.** With no record ahead of the clock, which is always so on a live clock, "jump to next case/alert" rewinds to the most recent one. Without this, the tour did nothing on live data.
- **Clock skew.** Clerk tokens are accepted with 60 s of skew (was 5 s). A laptop's Docker VM clock lags after sleep, and fresh tokens were refused as "not yet valid".
- **Workers wait for the backfill.** `analytics.live` and `agents.plant` wait while live data trails real time by more than 15 minutes (`clock.live_lag`), during the first backfill or a catch-up after a stop.
  - Measured locally: the 6-month backfill took about 95 minutes, not the 12 that ProcessSimulator's guide gives, while analytics ran at the same time.
  - The first full analytics pass took 54 minutes, then about 27 s per 10-minute run.
- **First-start review.** On first start, the plant agents review the newest open case whatever its age. Every case is older than the 2-day horizon after a backfill, so otherwise nothing would be reviewed.
- **Routing action requests.** The router sees which agents can propose (`[can propose actions]`) and sends action requests to one of them, even when the question also asks for a diagnosis. Before this, such a question went to diagnostics, which cannot propose.
- **Chat history** (`GET /chat`) checks the session owner. It took no user before and always failed.

**Walk-through on live data** (6 months of history, judged by eye):
- **Detection:** the jump lands an hour before the latest case, with a failure mode and its confidence.
- **Investigation:** the agent explained a converter cooling event from trends, alerts and procedures, with citations. It disagreed with the matcher's stiction hypothesis and named a gas ratio drop instead.
- **Propose and approve:** after the routing fix, a work order was proposed with cited reasons; an approver approved it, a visitor could not, and it appeared in the graph. It had no cost, because the documents give none for that job.
- **Cross-plant:** a urea alert was attributed to the ammonia plant's rate cut.
- The unattended agents reviewed each new case within 10 minutes of it opening.

**Deferred** (owner's call, 2026-12-15):
- **Deployment:** provider and domain; see `docs/plans/part5-hosting.md`.
- **Chat cost:** an answer costs $0.40 to $0.73, so the $2 daily budget allows 3 or 4 questions. Raise the budget or use a cheaper model.

## 2026-12-09: Live operations (part 4, PR 4)

**Decision.**
- **Volume.** In a live database, `ts_points` chunks are compressed after 7 days and raw points are kept 12 months. A continuous aggregate (`ts_hourly`, mean of good values per hour) keeps history beyond that, and `TimeSeriesReader.hourly` reads it, capped by the clock.
  - The aggregate refreshes up to 330 days back, inside the raw retention, so a refresh never sees dropped raw data. Only changed buckets are recomputed.
  - These policies are applied by the simulator's start script (`shared/migrations/live/`), not by `migrate`, so batch and test databases don't get background jobs.
- **LLM spend ledger.** The ledger moves to the database (`llm_spend`) for services that share a cap: the API's chat ($2 per user per day) and the plant agents ($3 a day). Caps then hold across containers and restarts. Offline jobs (docgen, onboarding) keep the local file.
- **Unattended plant agents** (`python -m agents.plant`, every 10 minutes): the reliability agent reviews each case analytics open, once (`plant_agent_runs`), and may propose a work order.
  - Cases more than 2 days old (plant time) when first seen are skipped, so the 6-month backfill doesn't spend the budget on history.
  - When the day's budget is used up, the remaining cases wait.
- **Docker Compose, profile `live`:**
  - `simulator`, with its own volume;
  - `analytics`, which loads the registry and documents on its first start and then runs live analytics;
  - `agents`;
  - `api`.

  The last three share one image (`docker/app.Dockerfile`) and only connect to the database. The web front end is not containerised yet.
- **PLAN.md** brought in line with these decisions (part 5 of the requests).

## 2026-12-09: Live analytics (part 4, PR 3)

**Decision.**
- **Explicit baseline windows.** Detectors learn from an explicit baseline window (`analytics.data.BaseWindow`: a learning period with exclusions) and give verdicts from its end. Batch runs keep the old default (each detector's `baseline` at the start of the data) and their results are unchanged.
- **Baseline versions** (`analytics_baselines`):
  - version 1 learns from the first 7 days of live data;
  - every 30 days a new version learns from the previous 30 days, leaving out times with alerts or cases (padded 12 h before) and the 2 h after simulator upgrade seams.
  - A version applies from its `valid_from` to the next one.
- **Incremental runs** (`python -m analytics.live`, every 10 minutes) re-detect the current segment (its learning period plus everything since `valid_from`) and reconcile with what was written.
  - Alerts are keyed by (category, start, first equipment) and cases by (failure mode, opened), so ids stay stable and records update in place.
  - Earlier segments are left alone. An alert still active at a refresh is extended, not duplicated; one not seen again is cleared at the refresh. Open cases from earlier segments can take new alerts.
  - On 45 days of real live data, the first catch-up took 40 s and a later run 21 s.
- **Normal events:**
  - explanations use the operator journal when there is one (with who made each change), else SP and MODE changes from the data;
  - alerts starting within `alerts.seam_quiet` (2 h) of a `SITE` journal entry are dropped;
  - on live data only (`analytics.live.min_deviation_frac`, 0.015 in this pack), values and control errors closer than 1.5 % of span to normal are never flagged, for recalibration steps. On the batch demo the same rule would drop 3 alerts and break committed records, and batch runs have no recalibration.
  - Shipments are already a pack operating state.
- **Live site build:** `python -m simulator_service.site <pack> --live` loads the registry, using the tag dictionary the simulator wrote, and the documents into a live database.

## 2026-12-09: Approved changes reach the live plant (part 4, PR 2)

**Decision.**
- In a live database, approving a `setpoint_change` proposal writes a row to `plant_commands`. The engine's inbox (`CommandInbox` in `simulator_service/live.py`) hands pending rows to the engine at its next scan, and the engine marks each one applied or rejected with the plant time and a reason.
- `approvals.sync_commands` copies the result onto the proposal. It runs before proposals are listed or decided.
  - Applied: status `applied`, with `applied_at`.
  - Refused by the plant: the status stays `approved`, and the reason is in its attributes. This keeps it apart from a human rejection.
- The journal records the approver as `user:<id>`.
- A `setpoint_change` may target an SP, MODE (0 or 1) or OP tag.
  - A pack can list tags proposals must not target (`plants[].not_settable` in `pack.yaml`; here `UREA:FIC-102.SP`, rewritten by the ratio cascade every scan). These reach the graph as tag attribute `settable: false`.
  - The cascade rule for setpoints stays.
- In replay, `applied_at` and the plant's result are hidden until the reader's clock passes them.
- With batch data, approved changes are logged only, as before.

## 2026-12-09: Live integration (part 4): the engine writes through PlantMind's writer

**Context.** ProcessSimulator's live mode runs the site around the clock. PlantMind will be hosted online, and it must never be able to reach the answer key, the engine's checkpoint or the site file. The plan is `docs/plans/part4-live.md`.

**Decision (approved).**
- ProcessSimulator's `LiveSite` runs in its own `simulator` container from the pinned releases, with its output folder on its own volume. A PlantMind start script (`simulator_service/live.py`) passes it PlantMind's writer, which writes TimescaleDB, and later an inbox over approvals. This is the engine's documented interface, so ProcessSimulator is not changed. PlantMind's other containers only connect to the database.
- Rejected:
  - one container for both, which would put the key on the agents' filesystem and restart the plant on every deploy;
  - tailing `site.sqlite`, which needs a volume shared with the key;
  - reading `site.sqlite` directly, which adds a second store.
- A live deployment uses its own database (`plantmind_live`). Batch demo databases are unchanged.
- In a live database, approved setpoint, mode and output proposals go to the simulator's inbox. In batch they stay logged only (rule 8).
- Normal events (shipments, recalibration steps, upgrade seams, tags not to target) are pack settings read by generic core mechanisms.

**Data.**
- Live data is real UTC (no shift).
- `ts_snapshot` holds each tag's latest value, which the read API adds to archived points up to the clock.
- `ts_journal` holds operator entries with the user.
- `runs.kind` is `batch` or `live`, and a live run's `end_ts` moves with every write.

## 2026-12-08: Work-order results hidden until the closure in replay; Clerk live

**Context.** The graph keeps one current version of each record, and the clock decides only whether a record shows. A work order appears from its open date; if its finding and actual cost are written onto it at closure, anyone replaying a time between open and close would see them (track F's request).

**Decision.** The graph view hides a work order's `finding` and `cost`, and its `found` edges, while its `closed_at` lies after the reader's clock (as it already did for `closed_at` and the status). A work order with no `closed_at` is shown as it stands, so an open job's estimated cost stays visible. Track F's records keep findings in a dated completion report as well. The approval endpoint now passes the user's role to `approvals.decide`, a second check behind the endpoint's own. Clerk keys are set; dev login (`PLANTMIND_AUTH=dev`) is for local use only.

## 2026-12-08: Agents, tools and approvals (track D)

- **`find_alerts` (contracts-v1.1 fields):** each `AlertSummary` carries `category`, `explanation` and
  `explained_by` (target id, kind, `lag_minutes`, event time, and for operator actions previous and new value), and
  the tool filters by `plant`.
- **New tools** (`agents/tools/spec.py`, track D's contract): `search_documents` (wraps `knowledge/search.py`),
  `get_procedure` (current SOP sections for a task, whole and in order, scoped to the equipment's unit),
  `find_work_orders` (by equipment and its components, case or status), `find_shift_logs` (document nodes with
  `doc_type = shift_log`, newest first; **track F should write shift logs that way**, and work orders as
  `work_order` nodes with `targets`, `spawned` from their case, `found` and `used` edges), `find_proposals`,
  `open_case` (no approval) and `propose_work_order` / `propose_setpoint_change` / `propose_schedule_change`.
  Document chunks are read only for documents the session's graph view shows.
- **Roster** (`agents/roster/`): see 2026-12-18 (chief, diagnostics, reliability, operations). Originally six
  agents including economics, compliance and supervisor; superseded. Prompts hold roles and ways of working
  only; plant knowledge comes through tools. `agents/agent.py` (the slice agent) is replaced by
  `agents/orchestrator.py`.
- **Proposals are shared plant records** (no `session_id`), so every approver sees them; `requested_by` names the
  visitor (`user:<id>`) or agent. Expiry: 24 h of plant time after `event_time`, written by `system:expiry` as a
  decision at `expires_at` (so a session replaying an earlier time still sees it pending and may still decide it).
  An approved work order becomes a `work_order` node (source human, the approver) with `resulted_in`, `targets` and
  `spawned` edges; an approved setpoint or schedule change is logged only (`attributes.applied = false`).
- **Cascade-driven setpoints are refused by a data rule, not a pack list:** a setpoint that moved more than 6 times
  in the past day of plant time is written by a controller (the same threshold analytics uses to tell operator
  actions apart). It catches `UREA:FIC-102.SP` with no pack-format change. If a pack ever needs to list such tags
  explicitly, that is a pack-format change for its owner. Setpoints must also be SP tags and inside the tag range.
- **`approvals.decide(conn, session_id, proposal_id, *, approve, user_id, role="approver", note=None)`** matches
  the call in track E's decision endpoint; E verifies the role from the Clerk token. Errors: `ProposalNotFound`
  (LookupError), `ApprovalError` (ValueError), `NotAllowed` (PermissionError).
- **Budgets:** daily caps as ledger jobs in `shared.llm_budget`, no contract change: `chat:<user>:<UTC date>` ($2)
  and `plant:<UTC date>` ($3, for unattended agents in part 4). Each model call is checked before and charged
  after; a run stops with a note when the budget runs out. A fallback model the ledger has no price for is charged
  at Opus 5.5 rates. Per run: `task_budget` 120k tokens, at most 14 loop steps.
- **Caching:** tools then the agent's system prompt (breakpoint) are frozen per agent; the plant clock and the
  question go in the user turn; automatic caching moves a second breakpoint along the loop.
- **Chat history** is stored in `chat_messages` (text only, last 10 turns replayed); the request's `history` is
  ignored.
- **LLM tests** (`tests/test_agents_llm.py`) are opt-in (`PLANTMIND_LLM_TESTS=1`), run on the dev database and are
  charged to user `llm-tests`'s chat budget. First run: moments 2, 3 and 4 passed for $1.03 in total (moment 3's
  reliability agent made 27 tool calls, $0.53). Moment 2 cites the manual; citing a past work order waits on
  track F's records.
## 2026-12-08: Web front end and its API (track E)

- **Next.js 16 app in `web/`** (App Router, client components, plain CSS, Cytoscape for the graph, hand-made SVG
  trend charts). The browser talks only to the Next.js origin; `/api/*` is forwarded to the agent API
  (`PLANTMIND_API_URL`, default `http://localhost:8000`). The web app reads the repo's `.env`. The slice page
  (`web/slice/`) is removed and the API no longer serves `/`.
- **Login (`agents/auth.py`).** Clerk session tokens are verified with Clerk's public key (JWKS URL read from the
  publishable key, or `CLERK_JWT_KEY`); the role is `metadata.role` in the token (session token template, see
  `docs/tracks/E.md`), missing means `visitor`. Until the keys exist, `PLANTMIND_AUTH=dev` accepts
  `dev:<user>:<role>` tokens; it is never on by default, and with neither configured the API answers 503.
- **Sessions belong to their user:** every `/api/sessions/<id>/...` route checks `plant_clock.user_id` against the
  caller (404 otherwise). The browser remembers its session per user and creates one (live) if it is gone.
- **Read endpoints** (`agents/read.py`), all through the session's clock-capped reader and graph view: plant
  (hierarchy, latest values, active alerts per equipment), alerts (with `kind`: fault, control_loop, upstream,
  operator, data_quality, and their `explained_by` targets with plant), cases (timeline, evidence, suspected
  failure modes, remaining life), work orders, proposals (a pending one past `expires_at` shows as expired),
  graph neighbourhood, nodes by type, documents (list, read by chunks, search), KPIs (hourly means over the pack's
  expressions). The asset hierarchy is cached for a minute (assets carry no event time).
- **Latest values in the plant view** read a 6 h window and fall back to `TimeSeriesReader.latest` only for tags
  silent in it: `latest` scans the whole hypertable up to the clock (0.6 s on the site). A lower bound in
  `latest` itself would be a data-layer change.
- **Jumps:** clock action `jump` with a target (`case`, `alert`, or an alert kind such as `fault` or `upstream`)
  and an optional `lead_minutes` (seek that long before, then play, so the visitor watches the record appear). The
  API reads shared records up to the data's latest time to find the next time, and returns only that time.
- **Approvals:** `POST /api/sessions/<id>/proposals/<id>/decision` (`approve` | `reject`, optional note) answers
  403 to non-approvers, then calls `agents.approvals.decide(conn, session_id, proposal_id, *, approve, user_id,
  note) -> dict` (track D; 501 until it exists). `LookupError` maps to 404, `ValueError`/`PermissionError` (e.g.
  expired, not pending) to 409.
- **Guided tour** of the four moments is generic: buttons jump to the next case or upstream-explained alert found
  in the data, or open the cases and approvals pages; no process names.
- **Guard test covers `web/`** (`.ts`, `.tsx`, `.js`, `.css`, `.html`, outside `node_modules` and `.next`). Four
  ordinary words that the pack also uses (`export`, `bottom`, `middle`, `ratio`) are added to its generic list.
- **Chat** keeps its history in the browser and sends it with each question, as the endpoint already takes it; D
  may persist it in `chat_messages` without an API change.
## 2026-12-08: Event-driven records (track F)

**Decision.** `docgen/events/` writes work orders and shift logs from what happened up to a given plant time
(`--until`, default the data's latest time), read only through the data layer: cases and alerts from a graph view
capped at that time (so a future `closed_at` or `cleared_at` is masked), operator actions from the read API with the
analytics' cascade filter (`analytics.explain.operator_actions`, reused rather than copied). Settings and prompts are
pack config (`docgen/records.yaml`, `prompts/records_system.md`, `work_order_request.md`, `work_order_report.md`,
`shift_log.md`).
- **Work orders:** one per case, raised 2 h after it opens, targeting the equipment the suspected failure mode
  affects. Closed 4 h after the case closes (the signal returned to normal). Without the key the records can only
  confirm what the analytics suspected or find nothing: a case that closed within 12 h is "no fault found", others
  are repaired. Hours and cost come from pack tables (by outcome and priority, times a labour rate).
- **Shift logs:** one per plant per 12 h shift (06:00 and 18:00, crews A-D), listing operator actions, alarms
  raised and cleared and work-order activity. Busy shifts get an LLM-written handover; quiet shifts a fixed short
  note. Logs report what operators see, never causes.
- **Graph and search:** work order node `wo:WO-…` (`spawned` from its case, `targets` its equipment, `source=human`,
  actor `records:<pack>`); documents `doc:<PLANT>:WO-…@A` (request, dated when raised), `doc:<PLANT>:WO-…-CR@A`
  (completion report with findings, hours, cost, dated when closed) and `doc:<PLANT>:LOG-<yyyymmdd>-<SHIFT>@A`
  (dated at shift end), chunked and embedded like other documents, so the clock reveals each at its date.
- **Findings and cost stay off the work order node** (`finding`, `cost` are left empty, no `found` edge): the graph
  view masks only time-valued props, so they would show before the job was done. They are in the completion
  report. *Request to the contract owner:* mask `finding` and `cost` (and `found` edges) until `closed_at` passes;
  then the writer can fill them.
- **Bodies are generated once and committed** (`documents/<PLANT>/records/raw/<key>.md`) under the `docgen` budget
  (Batches API, Opus 5.5, effort low). Keys are minutes or days from the start of the data, never dates, and bodies
  carry clock times only, so reloading the same runs on another day reuses them; headers with dates and record
  numbers are added by code at write time.
- **Incremental:** running again with a later `--until` adds only new records and closes work orders whose cases
  have closed since (`tests/test_records_site.py` checks that three incremental runs equal one run). For the live
  plant, `generate` then `write` on a schedule (part 4).

## 2026-12-08: An operator change left in force stops explaining after 24 h (track F)

**Context.** Rule A labelled any alert on equipment whose setpoint or mode was changed and left changed as an
expected response, with no time limit, so a real fault developing days later on the same equipment was hidden
(noted in the track B decision).

**Decision.** Rule A expires: a change explains alerts on its equipment for `explain.in_force_for` after it was made
(pack setting, default 24 h). Rules B and C keep their own windows. On the demo runs every rule-A explanation came
within 11 h of its change, so alert and case counts are unchanged (AMM 33 alerts, 2 cases; UREA 38, 5).
`tests/test_analytics_settings.py` plants a setpoint change on day 4 and a drift on the same equipment from day 7:
the drift is no longer explained, and still is with the old behaviour (a 365-day expiry).

**Consequences.** A slow process response that first shows more than 24 h after a change on the same equipment
raises an unexplained alert; raise `in_force_for` for that plant in the pack if that happens.

## 2026-12-08: Analytics settings in the pack (pack format, track F)

**Decision.** `pack.yaml` gains an optional `analytics:` section (`AnalyticsSection` in `shared/schema/pack.py`),
additive: `defaults` for every plant and `plants: {CODE: ...}` overriding them field by field
(`shared.packs.analytics_settings(pack, plant)` merges them). Sections: `baseline` (with `by_class` by instrument
class, never by tag), `data_quality`, `control_loop`, `alerts` (merge gap, evidence memory, high-severity z),
`cases` (threshold, window), `explain` (response and cross-plant windows, cascade filter, and `in_force_for`, how
long a change left in force keeps explaining alerts), `remaining_life`. Every field is optional; one left out keeps
the core default, which is today's tuning. Durations are written `30min`, `2h`, `3d` (or seconds).

Per plant, `operating_states` list known normal behaviour: a condition on one tag (`above` or `below` a value), a
`hold` after it ends, and the tags it `explains`. An alert whose tags are all explained by a state that holds at
its start (or ended less than `hold` before) is an `expected_response` with an `explained_by` edge to the
condition tag, kind `operating_state` (new edge-props kind, documented in `shared/schema/edges.py`; no new
`AlertExplanation` value). The validator checks tags (and warns about settings for a plant the pack does not list).

**Consequences.** Plant-specific tuning and normal-operation rules leave core code. Analytics read the pack through
`shared.packs`; the core still names no tag. `python -m analytics.run` now takes the pack folder.

**First operating state** (`packs/ammonia_urea/pack.yaml`, UREA): `nh3-shipment`, `FI-105` above 100 t/h (never
"above 0": it reads a few t/h of noise when idle), `hold` 12 h, explaining `LI-100` and `FI-105`. The demo runs
have no shipment (`FI-105` peaks at 23 t/h), so it changes nothing there; a synthetic test covers it. The pack
lists every setting with today's value, so the tuning is visible in the pack; `test_analytics_site` pins the
counts.

## 2026-12-08: Login with Clerk

**Decision.** Clerk, not Auth0: it is built for Next.js, so the web track gets sign-in with little code, and two roles are enough. Roles live in each user's public metadata (`visitor` by default, `approver` set by AJ in the Clerk dashboard) and are included in the session token. The agent API verifies the token and checks `approver` on approval endpoints.

**Consequences.** Keys `CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY` in `.env`. Revisit Auth0 if customers need their own enterprise SSO.

## 2026-12-08: contracts-v2 built (tag `contracts-v2`)

Implements the 2026-12-07 live-plant decision. Simpler choices than the proposal, same behaviour:
- **Data's latest time** is `min(runs.end_ts)` over plants, read at query time, rather than a new `site_clock` table. Batch loads set it to the run end; the live ingest path (part 4) moves `end_ts` forward. `plant_clock` loses its fixed `sim_start`/`sim_end` copies and gains `mode` (`live` default, `replay`).
- **Clock API:** `create_session(..., mode="live")`, `go_live`, `replay`; `play`, `pause`, `set_speed` and `seek` switch to replay at the current time. `state()` adds `mode`, `live_time` and `behind_live_s`. HTTP: actions `live` and `replay` on the existing clock endpoint instead of separate routes; `POST /api/sessions` takes `mode`.
- **Shared records:** agent- and user-written nodes and edges no longer need a `session_id` (they may carry one for a private conversation); analytics, pack and other writers still must not. The type limits are unchanged (agents and users write cases, work orders, proposals).
- **Proposals:** statuses add `expired` and `applied`; props add `requested_by`, `expires_at`, `applied_at`. `decided_by`/`decided_at` hold the approver or rejecter (no separate `approved_by`). Expiry (24 h of plant time) and the approver-role check are enforced in `agents/approvals.py` (track D).
- **Chat history:** new `chat_messages` table, per session, deleted with the session.
- **Caps approved by AJ:** F $10 (docgen budget), $2 per user per day for chat, $3 a day for unattended plant agents. Login provider still open (recommended Clerk).

## 2026-12-07: One live plant; sessions become a time machine (contract v2)

**Status.** Approved by AJ on 2026-12-07, including the recommendations under Open questions (one shared plant; visitors ask and draft proposals, approvers approve; $3 a day plant agent budget). Not built yet. Source: `docs/requests/recommended-changes.md` part 2 and ProcessSimulator's `docs/live-mode.md`.

**Context.** ProcessSimulator now has live mode: one site running in real time with 6 months of history from its first start, random faults, and setpoint changes accepted through an inbox. Its contract: timestamps are real UTC, nothing exists after the store's `meta.now`, and readers may replay any past time but never pass `now`.

**Proposal.**
1. **One live plant, shared by every visitor.** The demo is the always-running site. A visitor sees the plant as it is now; coming back days later, they see what happened meanwhile and what the agents did.
2. **Clock modes.** A session's clock is either `live` (follows `now`, capped at the data's latest time) or `replay` (today's anchored clock with play, speed and jump, capped at the same latest time). New sessions start in `live`. "Rewind to the showcase fault" switches to `replay`; "back to live" switches back. For batch runs (tests, CI, offline demos) the latest time is the run's end, so both modes work unchanged on batch data.
3. **Plant records are shared.** Cases, findings, work orders, proposals and approvals written by agents running unattended on the live plant have no `session_id`, like analytics alerts. `session_id` stays only on chat history, a visitor's private notes and anything an agent writes while answering one visitor's chat. A replaying visitor sees shared records as of their clock (the graph's as-of view already does this by event time).
4. **Who does what.**
   - Visitors (any login): watch, use the time machine, and chat with agents within a per-user daily cap. A visitor's chat may ask an agent to draft a proposal; it is tagged with the visitor and still needs an approver.
   - Approvers (AJ and the team, a role in the auth provider): approve or reject proposals.
   - Proposals nobody handles expire after 24 h of plant time (status `expired`), so stale setpoint changes are never applied late.
5. **Approved changes are applied** (with part 4): an approved setpoint, mode or output change goes to the simulator through an inbox over `approvals.py` and appears in the journal under the approver's name. `UREA:FIC-102.SP` and other cascade-driven setpoints are refused at proposal time (pack rule).
6. **Batch stays.** `open_run`, the one-time shift for batch runs, and today's tests stay. Live data is not shifted.

**Contract change (v2: shared agent records change `session_id` semantics, so not additive).**
- `plant_clock`: add `mode` (`live` | `replay`); `sim_end` becomes "the data's latest time" read from a site clock row (`site_clock.now`, written by the ingest path: run end for batch, `now_ms` for live), not a fixed column.
- Records: agent-written cases, findings, work orders and proposals get `session_id` NULL; chat and notes keep it. Proposals gain `status` (`pending`, `approved`, `rejected`, `expired`, `applied`), `requested_by`, `approved_by`, `expires_at`, `applied_at`.
- Ingest: a live path beside `open_run` (the simulator's writer interface into TimescaleDB), designed in part 4. Contract 4 gains it; `open_run` is unchanged.
- Agent API: session creation takes a mode; a `/clock/live` and `/clock/replay` pair; approvals need the approver role.

**Replaces or changes.**
- "Per-user sessions for self-serve" (2026-12-03): per-user clocks stay, as a time machine; the private layer shrinks to chat and notes; one shared story instead of a story replayed per visitor.
- "Time series in TimescaleDB with a demo clock": no time shift for live data; the clock caps at the site's latest time, not a run end.
- "Agents are advisory until live mode": ends once part 4's inbox is built; until then approved setpoints stay logged only.
- "Upstream requests": live mode, multi-year runs and fault generation are built; the list is cleared.

**Open questions, answered (recommendations approved).**
- *One shared plant for every customer, or one each?* Recommend one shared plant for the demo: a plant per customer means a simulator, 1.4 GB of history and an agent budget each. Keep `site` in the schema so a second site is possible later.
- *Can visitors only watch, or ask and propose?* Recommend ask and draft proposals (chat under a per-user daily cap), with approval reserved to approvers. Watching only would hide demo moments 2 and 3.
- *Agent budget.* Unattended agents need a daily plant budget (part 4, item 9). Suggest $3 a day to start, separate from per-user chat caps.

**Order.** On approval: the contract change (clock modes, shared records, proposal fields) as one small PR tagged `contracts-v2`, then tracks D, E and F on batch data with the new clock, then part 4.
## 2026-12-07: Simulator pinned to the live-mode release; FI-105 added

**Context.** ProcessSimulator released `plantsim-v0.4.0`, `ammsim-v0.3.0` and `ureasim-v0.2.0` (live mode) and regenerated the demo runs. UreaSim adds `UREA:FI-105`, NH3 export from T-100 to ships (UreaSim ADR 0014). The ammonia run is byte-identical; the urea run has a new noise realization and spike artifacts on different tags, with the same faults.

**Decision.**
- `FI-105` belongs to T-100 beside `FI-104` and `LI-100`. The storage tank manual and `SOP-NH3-SUPPLY` bodies were hand-edited rather than regenerated (no LLM spend): shipments are normal operation (at about 80 % level, a ship loads 15,000 t at about 600 t/h for about 25 h), and with no ship loading `FI-105` reads a few t/h of noise and offset, so "a ship is loading" means `FI-105` above about 100 t/h, never "above 0". The P&ID is rebuilt from the registry.
- `pack.yaml` gains an optional `simulator:` section (pack format, additive): the core release and each plant's release. A snapshot of each plant's `tags.csv` is committed under `tests/fixtures/simulator/<release>/`.
- `tests/test_simulator_contract.py` runs in CI: every plant is pinned; every registry, failure-mode and KPI tag is in the snapshot and every snapshot tag is owned in the registry (the validator, fed the snapshot); the snapshot has the columns the adapter reads. A local test, skipped when the runs are absent, checks the real runs' `tags.csv` equals the snapshot.
- Results on the new runs: all tests pass unchanged. UREA has 38 alerts (was 39) and 5 cases (was 7). The two cases that went away were single-alert false positives that closed on their own (biuret at day 17.3, one alert on PI-401/TI-401; condenser fouling at day 21.6, one alert on AI-702); every fault case opens at the same time as before.

**Upgrade procedure** (also in CLAUDE.md): (1) ProcessSimulator tags new releases; (2) regenerate the demo runs there; (3) update `simulator:` in `pack.yaml` and add the new `tags.csv` snapshots under `tests/fixtures/simulator/<release>/` (remove the old ones); (4) run `tests/test_simulator_contract.py` and `python -m shared.packs validate packs/<pack>`; (5) apply any tag renames or additions to the registry, failure modes, KPIs and documents; (6) rebuild the site, run the full suite with the runs present, explain any moved windows or counts; (7) merge.

## 2026-12-04: Urea registry review closed

**Decision.** The urea carbamate recycle pump uses the number on the drawing and in the tag list, `LV-501` (class pump), replacing the invented `P-501`. The unnumbered LP decomposer / condenser keeps `E-501`, now confirmed. No registry items carry onboarding confidence any more.

## 2026-12-04: Equipment ends on plant-to-plant feeds (track A)

**Decision.** A `pack.yaml` feed may name `from_equipment` and `to_equipment` (equipment ids in the source and
destination plants' registries); either may be left out when that end isn't modelled. The validator checks they
exist. Ingest can add an equipment-to-equipment `feeds` edge across plants next to the plant-level one.

## 2026-12-04: Onboarding agent choices (track A)

- **One structured-output call per attempt**, up to three attempts. The model returns the hierarchy (registry
  schema with empty tag lists) and one owner per tag; the code puts tags on owners, so a tag can't be listed twice
  by mistake. A retry is a fresh request holding the plant inputs (cached prefix), the rejected draft and the
  validator's errors, not a replay of the earlier turn (thinking blocks can't be edited out of a replay).
- **`sources` and `confidence` are required in the schema sent to the model** (optional in the pack format, which
  also holds reviewed registries); the draft loop rejects items without them. Per-tag confidence goes in the
  review file (`<draft>.review.md`), since the registry format has no per-tag provenance.
- **Inputs:** the adapter's registry seed and tag list, and the run folder's top-level `*.md` documents. The unit
  folder (for the HMI layout) defaults to `<run>/../..`; `--unit-dir` overrides it.
- **No server-side refusal fallback** for this offline job: a fallback model would bill at prices the budget
  ledger doesn't know. A refusal stops the job with an error.
- **A plant may be listed in `pack.yaml` before it has a registry**, so it can be onboarded; the validator
  reports the missing registry.
- **Reviewed registries drop `confidence`** on items the reviewer accepts; items that keep one (e.g. invented
  equipment numbers) show as validator warnings until confirmed.

## 2026-12-04: KPI section of the pack format (track A)

**Decision.** KPIs live in an optional `kpis.yaml` in the pack (`KpisFile` in `shared/schema/pack.py`). Each KPI
has a plant, category (production, efficiency, energy, quality, emissions), units, `better` (higher or lower), an
optional target, an `aggregate` over the reporting period, and an `expression`: arithmetic over tags in braces
(`{FI-702} * 24`, `{AMM:FI-401}` for another plant's tag; functions min, max, abs only). `shared.packs` parses
expressions with a whitelisted AST (`kpi_tags`, `evaluate_kpi`) and the validator checks plants and tags.

**Consequences.** KPIs that need more than arithmetic on time-aligned tag values (e.g. lab-only quantities or
cumulative counters) need a format change later. Evaluating KPIs over time (which resample, which period) belongs
to analytics.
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
- **Urea documents (after the urea registry merged).** Class tables that differ by service are overridden per
  plant (`manuals_by_plant`, `spare_parts_by_plant` in `docgen.yaml`; e.g. the urea reactor has no catalyst), the
  superseded revision is limited to the ammonia compressor manual (`superseded[].plant`), and the generator's
  run-file sections of the process description are left out of prompts (`drop_sections`). The pack has no
  urea-specific failure modes yet, so urea manuals cover generic failure modes plus the writer's own knowledge.
- **Urea registry final (LV-501).** The 7 urea documents that named the pump's old id `P-501` were regenerated
  after the review renamed it `LV-501` ($1.02); the other 5 don't mention the pump and were kept.
- **Vector search candidates.** pgvector's HNSW scan returns at most `hnsw.ef_search` rows (default 40) before a
  WHERE filter, so searches got fewer candidates than asked. `search_documents` now sets `ef_search` to the
  candidate count and `hnsw.iterative_scan = strict_order` (pgvector 0.8) for its vector query.
- **Search scope.** With both plants in, a symptom query that names no plant can rank the other plant's manual
  first. Agents should pass the equipment they investigate as `node_ids`.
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

## 2026-12-04: Alert explanations and remaining life in the schema (contract change, track B)

**Context.** Track B labels alerts that follow operator setpoint or mode changes as expected responses, attributes
alerts in a downstream plant to events or alerts in the feeding plant, separates data-quality and control-loop
alerts from process alerts, and estimates remaining life on cases. Operator events are not graph nodes.

**Decision.** `AlertProps` gains `category` (process, data_quality, control_loop; default process) and
`explanation` (expected_response, upstream_plant, or None = unexplained). A new edge `explained_by` links an alert
to the setpoint or mode tag of the operator change that explains it (props: kind, event_time, previous, value,
lag_minutes) or to an earlier alert it follows from (e.g. in the feeding plant). `CaseProps` gains
`remaining_life` (trend extrapolation to a limit, estimated at a stated plant time from past data only).

**Consequences.** Explained alerts stay visible but open no case. Operator events stay derived from SP/MODE tags;
the edge points at the tag and carries the event time. All new fields are optional, so existing writers are
unaffected.

## 2026-12-04: Track B analytics choices

**Context.** Track B (data and analytics) needed choices the plan leaves open. All keep the core process-agnostic.

**Decision.**
- **One command for the site:** `python -m simulator_service.site <pack>` loads every plant with one time shift
  (earliest run start to the demo start day), loads the pack into the graph and runs analytics. Each step only
  talks to the database.
- **What the baseline detector watches depends on the tag's role:** a controlled PV is watched as its control error
  (PV - SP), so setpoint moves aren't deviations; a tag that ramps straight through the baseline window (an
  inventory) is watched as its rate of change; OP, SP, MODE and valve positions go to the control-loop checks.
  Tuning is per instrument class (`BaselineConfig.by_class`), never per tag name.
- **Data quality:** outages (bad points, one alert per DCS node outage), stuck values (silence far longer than any
  baseline gap; historians compress, so a frozen reading stores nothing) and spikes. Spikes are always removed
  before the other detectors; an alert is raised only for repeated spikes on one tag (2 within 3 days).
- **Operator events** come from `TimeSeriesReader.events`. Setpoints that move often (cascade slaves) are not
  operator actions. An alert is an expected response if an earlier change is on the same equipment and still in
  force, or on equipment in the same unit or upstream (`feeds`) within 12 h. Units widen the match because
  control valves sit outside the `feeds` chain.
- **Cross-plant attribution uses plant-level feeds** (`pack.yaml` `feeds`): an alert in the fed plant within 6 h
  after an operator action or an alert in the feeding plant gets `explained_by` edges to both (the operator change
  and the earliest process alert). The pack has no equipment-level cross-plant feeds yet; if track A adds them,
  the match can be narrowed to the feeding equipment.
- **Remaining life** is estimated once, when a case opens (later estimates would reveal the future through the
  graph): a 72 h linear fit of the strongest matched signature tag, to a generic action limit of baseline mean
  +-10 % of the tag's range. Pack-defined limits can replace it later.
- **Site tests** run on the real pack (`packs/ammonia_urea`, both plants) and both demo runs. (Until the urea
  registry merged they used a test-only fixture pack, since removed.)

**Consequences.** Alerts stay visible with a category and explanation; only unexplained process and control-loop
alerts open cases. A real fault on equipment whose setpoint was changed and left changed can be masked by the
"still in force" rule; oscillation and stuck checks are never masked.

## Upstream requests (ProcessSimulator)

- **Installable packages** (2026-12-09): a non-editable install of PlantSimCore misses `templates/process_physics.md` (read relative to the source tree, not package data). The live image installs the pinned sources editable as a workaround.
- **Live mode**, **multi-year horizon** and **fault-schedule generator**: met by live mode (plantsim-v0.4.0), integrated in part 4.
