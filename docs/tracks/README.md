# Phase 1 tracks

Three tracks run in parallel, one Claude Code session each, each in its own git worktree, branch and database.
Contracts are locked at tag `contracts-v1`. Read `docs/PLAN.md`, `CLAUDE.md` and `docs/DECISIONS.md` first.

| Track | Brief | Branch | Database |
| --- | --- | --- | --- |
| A. Onboarding + pack | [A.md](A.md) | `track/a-onboarding` | `plantmind_a` |
| B. Data + analytics | [B.md](B.md) | `track/b-analytics` | `plantmind_b` |
| C. Static docgen | [C.md](C.md) | `track/c-docgen` | `plantmind_c` |

Phase 2 (briefs drafted 2026-12-07; part 2 approved; D and E wait for the `contracts-v2` PR):

| Track | Brief | Branch | Database |
| --- | --- | --- | --- |
| D. Agents | [D.md](D.md) | `track/d-agents` | `plantmind_d` |
| E. Web | [E.md](E.md) | `track/e-web` | `plantmind_e` |
| F. Event-driven records, analytics in the pack | [F.md](F.md) | `track/f-records` | `plantmind_f` |

## Start a track

From the folder that holds `PlantMind` and `ProcessSimulator` (example for track A):

```
git -C PlantMind worktree add ../PlantMind-A -b track/a-onboarding main
cd PlantMind-A
cp ../PlantMind/.env .env        # then set PLANTMIND_DATABASE_URL to .../plantmind_a
python3.14 -m venv .venv && .venv/bin/pip install -e ".[test]"
docker compose -f ../PlantMind/docker-compose.yml up -d db
.venv/bin/python -m shared.db migrate                       # creates plantmind_a
.venv/bin/python -m simulator_service.writer packs/ammonia_urea
.venv/bin/python -m knowledge.ingest.registry packs/ammonia_urea
.venv/bin/python -m analytics.run packs/ammonia_urea
claude                           # then: "Read docs/tracks/A.md and start."
```

Tests use `<database>_test` (e.g. `plantmind_a_test`), so tracks never wipe each other's data. All tracks share
the one database container.

## Rules for parallel work

- **Write only in the folders your brief owns.** Tests go in `tests/test_<track area>_*.py`. Adding a dependency
  to `pyproject.toml` is fine; resolve the conflict on rebase.
- **Contract changes** (anything under `shared/`, `shared/migrations/`, `knowledge/graph.py`,
  `tests/conftest.py`) go in a small separate PR that merges first. Each track owns some contracts (see its brief);
  for others, stop and ask the user. After a contract PR merges, tag `contracts-v1.N` and the other tracks rebase.
- **Merging:** push the branch and open a PR when the track's tests pass; the user merges. Rebase on `main` before
  each PR. Merge small and often.
- **LLM spend** goes through `shared.llm_budget.Budget` with the cap in the brief. Check before each call, charge
  after. `python -m shared.llm_budget` prints spend so far. Never raise a cap without asking the user.
- **Never read `key/`** or scenario files, never edit ProcessSimulator, no process names in core code (the guard
  test enforces it).
- When a decision isn't covered, pick the simplest option, note it in `docs/DECISIONS.md` and carry on.
