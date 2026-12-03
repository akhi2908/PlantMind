# PlantMind

Agent environment for industrial plants. See `docs/PLAN.md` (architecture and build order), `docs/DECISIONS.md`
and `CLAUDE.md` (rules).

## Run the thin slice

```
python3.14 -m venv .venv && .venv/bin/pip install -e ".[test]"
docker compose up -d db
export PLANTMIND_AMM_RUN=../ProcessSimulator/AmmoniaSim/runs/demo   # a ProcessSimulator run folder
.venv/bin/python -m shared.packs validate packs/ammonia_urea         # registry vs simulator tags
.venv/bin/python -m simulator_service.writer packs/ammonia_urea      # load the run, shifted to today
.venv/bin/python -m knowledge.ingest.registry packs/ammonia_urea     # registry + failure modes -> graph
.venv/bin/python -m analytics.run                                    # alerts and cases -> graph
export ANTHROPIC_API_KEY=...                                         # for the chat panel
.venv/bin/uvicorn agents.api:app --port 8000                         # open http://localhost:8000
```

## Tests

```
docker compose up -d db
.venv/bin/python -m pytest -q        # DB tests use a separate database, plantmind_test
```
