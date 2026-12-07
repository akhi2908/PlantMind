# Track D: agents

**Status:** waits for the part 2 decision (DECISIONS.md, 2026-12-07, proposed) and its contract PR (`contracts-v2`).
Runs after E and F have started.

**Owns:** `agents/` (tools, agent loop, roster, approvals). **Contract owner for:** agent tool schemas
(`agents/tools/spec.py`) and proposal records. **LLM budget:** per-user daily chat cap and a daily plant budget for
unattended agents (amounts set by the part 2 decision; suggested $3 a day for the plant).

## Goal

Agents that investigate with evidence (demo moment 2) and propose actions a human approves (demo moment 3), on the
shared plant records and the session's clock.

## Work

1. **First task: bring `find_alerts` up to `contracts-v1.1`.** Add each alert's `category`, `explanation` and its
   `explained_by` targets (id, kind, `lag_minutes`) to `AlertSummary`. Without them the agent can't tell an
   operator-caused or upstream-caused alert from a real one, and moment 4 fails on the agent side. Test: on the
   site, an urea alert in the makeup-cut window comes back with `explanation = upstream_plant` and the ammonia
   setpoint among its targets.
2. **`search_documents` tool** wrapping `knowledge/search.py`, returning chunk text, document id, section and the
   nodes it describes, so investigations cite manuals and SOPs. Then tools for work orders and shift logs (from F)
   and for a procedure by task.
3. **Roster** of five or six agents (PLAN step 6), sharing tools; a supervisor routes.
4. **Proposals and approvals** in `agents/approvals.py` per the part 2 decision: statuses, approver role,
   expiry, cascade-driven setpoints refused (pack rule). Approved setpoints stay logged only until part 4.
5. **Cost:** prompt caching on the stable prefix; clock and question after the breakpoint; every call through
   `shared.llm_budget`.

## Done when

- Moment 2: asked about the ammonia fouling case, an agent cites a manual section and a past work order.
- Moment 3: an agent proposes a work order and a setpoint change; an approver approves one and rejects one; an
  unhandled one expires.
- Moment 4 from the agent side: asked why urea alerts rose on day 14.5, the agent names the ammonia makeup cut.
