# PlantMind

Agent environment for industrial plants. See `docs/PLAN.md` (architecture and build order), `docs/DECISIONS.md`
and `CLAUDE.md` (rules).

The product is the live plant: ProcessSimulator's engine writes every scan into PlantMind's database, and
analytics, agents and the web app run on that data as plant data. Batch run loads exist only as test and offline
fixtures (see the end of this file).

## Run the live plant

ProcessSimulator's live engine runs in its own container and writes into a live database (`plantmind_live`)
through PlantMind's writer (`simulator_service/live.py`). The image takes ProcessSimulator at the releases pinned
in `pack.yaml` from a local checkout (`PROCESSSIMULATOR_DIR`, default `../ProcessSimulator`). The first start
builds 6 months of history (about 95 minutes measured locally), then runs in real time. Analytics and the plant
agents wait until it has caught up.

```
docker compose --profile live up -d --build                      # everything; first start, and resumes after restarts
docker compose --profile live logs -f simulator
docker compose --profile live run --rm simulator --upgrade       # once, after a simulator upgrade
```

History is kept in Docker volumes (`pgdata`, `simdata`), so the 6-month build happens once. After a restart the
engine loads its checkpoint, catches up the downtime at high speed and goes back to real time. Only `--fresh` (or
`docker compose down -v`, which deletes the history) starts over.

The profile runs live analytics every 10 minutes (`analytics`, which loads the registry and documents into the
graph on its first start), the unattended plant agents (`agents`, $3 a day, needs `ANTHROPIC_API_KEY`), the API
(`api`, on port 8010; Clerk keys from the environment) and the web app (`web`, on http://localhost:3010, which
forwards `/api` to the API). The web app always follows live plant time; past data is browsed through the trend
windows. Approved setpoint, mode and output changes go to `plant_commands`, and the engine applies them at its
next scan.

Run any service by hand against
`PLANTMIND_DATABASE_URL=postgresql://plantmind:plantmind@localhost:5433/plantmind_live`:

```
.venv/bin/python -m simulator_service.site packs/ammonia_urea --live     # registry and documents into the graph
.venv/bin/python -m analytics.live packs/ammonia_urea [--once]           # live analytics
.venv/bin/python -m agents.plant [--once]                                # unattended plant agents
```

Raw points are compressed after 7 days and kept 12 months, with hourly means beyond that.
The engine's output folder (answer key, checkpoint) is the `simdata` volume, mounted by no other service.

On a server, add the overlay, which puts Caddy (HTTPS) in front and closes every other port. It needs
`PLANTMIND_DOMAIN` and `POSTGRES_PASSWORD` in `.env` (see `docs/plans/part5-hosting.md`):

```
docker compose -f docker-compose.yml -f docker-compose.prod.yml --profile live up -d --build
```

## Run the web app outside Docker

The agent API (port 8000) and the Next.js front end (`web/`, port 3000, which forwards `/api` to the API).
Login is Clerk when `CLERK_PUBLISHABLE_KEY` is in `.env`; until then use dev login (`PLANTMIND_AUTH=dev` on the
API, never in production), which offers a name and a role (`visitor` or `approver`) on the sign-in page. Point
`PLANTMIND_DATABASE_URL` at the live database above.

```
python3.14 -m venv .venv && .venv/bin/pip install -e ".[test]"
export ANTHROPIC_API_KEY=...                                         # for the chat panel
PLANTMIND_AUTH=dev .venv/bin/uvicorn agents.api:app --port 8000
cd web && npm install && npm run dev                                 # open http://localhost:3000
```

**Setting up Clerk:** see `docs/tracks/E.md`, "To do: Clerk".

## Documents (docgen)

Generated documents are committed under `packs/<pack>/documents/`, so ingest needs no LLM. To regenerate:

```
.venv/bin/python -m docgen prompts  packs/ammonia_urea   # write prompts to var/docgen/, estimate cost (free)
.venv/bin/python -m docgen generate packs/ammonia_urea   # Message Batches for missing bodies (docgen budget, $10 cap)
.venv/bin/python -m docgen build    packs/ammonia_urea   # assemble manuals, SOPs, P&ID, business data, index (free)
.venv/bin/python -m shared.llm_budget                    # spend so far
```

## Tests

```
python3.14 -m venv .venv && .venv/bin/pip install -e ".[test]"
docker compose up -d db
.venv/bin/python -m pytest -q        # DB tests use a separate database, plantmind_test
```

### Offline fixtures (batch load)

The slice tests and offline debugging load a finished ProcessSimulator run folder into the default database
instead of the live engine. This is a test path, not a second way to run the product.

```
docker compose up -d db
export PLANTMIND_AMM_RUN=../ProcessSimulator/AmmoniaSim/runs/demo   # a ProcessSimulator run folder
.venv/bin/python -m shared.packs validate packs/ammonia_urea         # registry vs simulator tags
.venv/bin/python -m simulator_service.writer packs/ammonia_urea      # load the run, shifted to today
.venv/bin/python -m knowledge.ingest.registry packs/ammonia_urea     # registry + failure modes -> graph
.venv/bin/python -m knowledge.ingest.documents packs/ammonia_urea    # committed documents -> graph + chunks
.venv/bin/python -m analytics.run packs/ammonia_urea                # alerts and cases -> graph
.venv/bin/python -m docgen.events write packs/ammonia_urea         # work orders, shift logs -> graph + search
```
