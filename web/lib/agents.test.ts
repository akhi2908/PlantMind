import assert from "node:assert/strict";
import { agentCases, agentKeyFromActor, pendingByAgent, proposalAgent, sourceKind } from "./agents";
import type { CaseSummary, Proposal } from "./types";

function proposal(partial: Partial<Proposal> & Pick<Proposal, "id" | "status">): Proposal {
  return {
    type: "proposal",
    label: partial.title ?? partial.id,
    plant: null,
    time: "2026-01-01T00:00:00Z",
    kind: "work_order",
    title: "t",
    reason: "r",
    payload: {},
    estimated_cost: null,
    requested_by: null,
    decided_by: null,
    decided_at: null,
    expires_at: null,
    applied_at: null,
    confidence: 0.8,
    case_id: null,
    work_order_id: null,
    ...partial,
  };
}

assert.equal(agentKeyFromActor("agent:reliability"), "reliability");
assert.equal(agentKeyFromActor("user:alex"), null);
assert.equal(proposalAgent(proposal({ id: "p1", status: "pending", actor: "agent:operations" })), "operations");
assert.equal(
  proposalAgent(proposal({ id: "p2", status: "pending", requested_by: "agent:reliability" })),
  "reliability",
);

assert.deepEqual(
  pendingByAgent([
    proposal({ id: "a", status: "pending", actor: "agent:reliability" }),
    proposal({ id: "b", status: "pending", actor: "agent:reliability" }),
    proposal({ id: "c", status: "approved", actor: "agent:operations" }),
    proposal({ id: "d", status: "pending", requested_by: "user:x" }),
  ]),
  { reliability: 2, _: 1 },
);

const cases = [
  { id: "1", source: "analytic" },
  { id: "2", source: "agent" },
] as CaseSummary[];
assert.deepEqual(agentCases(cases).map((c) => c.id), ["2"]);
assert.equal(sourceKind("analytic", "analytic:baseline"), "analytic");
assert.equal(sourceKind("agent", "agent:diagnostics"), "agent");
assert.equal(sourceKind("human", "user:alex"), "human");

console.log("agents checks ok");
