# Track A: onboarding agent and plant pack

**Owns:** `onboarding/`, `packs/ammonia_urea/` (except `packs/ammonia_urea/documents/` and `docgen/`, which belong
to track C), `.env.example`. **Contract owner for:** the pack format (`shared/schema/pack.py`, `shared/packs.py`).
**LLM budget:** `Budget("onboarding", cap_usd=5)`.

## Goal

Both plants are in the pack, with registries that pass the validator, and an onboarding agent that drafts a
registry from a plant's data and documents for human review.

## Work

1. **Onboarding agent** (`onboarding/`, offline, process-agnostic; plan Step 1 and `docs/DECISIONS.md`).
   - Inputs: the adapter's `registry_seed` (structured equipment and tag positions from the P&ID layout), the run's
     `tags.csv`, and the plant's `PROCESS_DESCRIPTION.md`. Never simulator source code, never `key/`.
   - Output: a draft `registry/<PLANT>.yaml` where every unit, equipment, component and tag assignment carries
     `sources` and `confidence` (already allowed by the schema), plus a short review list of low-confidence items.
   - Claude `claude-opus-5-5` via the Anthropic SDK, structured output against the registry schema. The draft must
     pass `shared.packs.validate_pack` before it is shown for review; feed validator errors back to the agent.
   - Never writes to the graph or commits; it writes a draft file the user reviews.
   - Command: `python -m onboarding.draft packs/ammonia_urea UREA --out <file>`.
2. **Check it on the ammonia plant.** Draft AMM and compare with the hand-curated `registry/AMM.yaml`: report
   tag-assignment agreement and equipment-class agreement. Aim for at least 85% of tags on the same equipment.
   Keep the comparison as a test that runs on a saved draft (no LLM call in CI).
3. **Urea plant.**
   - Add `UREA` to `pack.yaml` (`run_env: PLANTMIND_UREA_RUN`, the UreaSim run folder) and to `.env.example`.
   - Draft `registry/UREA.yaml` with the agent. **Stop and ask the user to review it** before committing.
     Record their corrections in the PR.
   - Add the plant-to-plant feeds (ammonia product and CO2 to the urea plant) under `feeds:`.
4. **Failure modes.** Add urea failure modes and more ammonia ones with signatures. You may use the generic causes
   and evidence tags in the simulator's `FAULTS` tables (what a fault type looks like), never a run's answer key
   or scenario (when or whether it happens).
5. **KPIs** (plant efficiency, production, specific energy). This adds a KPI section to the pack format: a
   contract change, so make it a small PR first (schema, validator, one test), then fill it in.

## Done when

- `python -m shared.packs validate packs/ammonia_urea` passes for both plants; the guard tests pass.
- The AMM comparison meets the target; the UREA registry is reviewed by the user and merged.
- Spend stays under the cap; note the actual spend in the PR.

Merge the pack change for UREA as early as possible: track B needs it to load and analyse the urea plant.
