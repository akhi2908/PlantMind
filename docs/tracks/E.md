# Track E: web

**Status:** ready (`contracts-v2` merged; login provider: Clerk).

**Owns:** `web/` (Next.js) and read-only endpoints added to `agents/api.py`. Chat, approvals logic and the agent
roster belong to D. **LLM budget:** none of its own; chat runs on D's per-user cap.

**Login:** Clerk (decided 2026-12-08). Role in the user's public metadata: `visitor` (default) or `approver`. The API verifies Clerk session tokens and reads the role from them; Next.js uses Clerk's components and middleware.

## Goal

The demo behind a login: the plant as it is now, a time machine to replay past faults, cases with their evidence,
the graph, documents and chat.

## Work

1. **Login** with Clerk, roles from public metadata; the API checks the role on approval endpoints.
2. **Clock bar:** `live` by default; rewind, play, speed and jump to next event switch to `replay`; "back to live".
   Shows when the session is behind live.
3. **Plant view:** units and equipment from the graph, latest values and trends through the clock-capped read API
   (never a direct query), alerts coloured by category; operator-caused and upstream-caused alerts shown as
   explained (from the alert's `explanation` and `explained_by`), not as faults.
4. **Cases:** timeline, evidence alerts, suspected failure modes, remaining life.
5. **Documents:** search and read, with links to the equipment they describe.
6. **Chat panel** on today's agent; it improves when D lands, with no change to the API.
7. **Approvals inbox:** pending, approved, rejected and expired proposals; approve and reject for approvers only.
   Build against the proposal fields in `contracts-v2`; D fills it.
8. **Read endpoints** the UI needs (cases, graph neighbourhood, documents, KPIs, work orders), all capped at the
   session clock. The core-folder guard test applies to `web/`.

## Done when

- A visitor logs in, sees the live plant, rewinds to the ammonia fouling fault and watches the case open (moment 1).
- The makeup cut shows on the urea side as attributed to the ammonia plant (moment 4).
- A non-approver can't approve (test on the API).
