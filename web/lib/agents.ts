// Helpers for Agents home / provenance badges: attribute proposals/cases to roster agents.

import type { AgentInfo, CaseSummary, Proposal } from "./types";

export function agentKeyFromActor(actor: string | null | undefined): string | null {
  if (!actor) return null;
  if (actor.startsWith("agent:")) return actor.slice("agent:".length) || null;
  return null;
}

/** Prefer provenance actor; fall back to requested_by when it looks like agent:<name>. */
export function proposalAgent(p: Proposal): string | null {
  return agentKeyFromActor(p.actor) ?? agentKeyFromActor(p.requested_by);
}

export function agentLabel(roster: AgentInfo[], name: string | null): string {
  if (!name) return "Agent";
  return roster.find((a) => a.name === name)?.title ?? name;
}

export function pendingByAgent(proposals: Proposal[]): Record<string, number> {
  const out: Record<string, number> = {};
  for (const p of proposals) {
    if (p.status !== "pending") continue;
    const key = proposalAgent(p) ?? "_";
    out[key] = (out[key] ?? 0) + 1;
  }
  return out;
}

export function agentCases(cases: CaseSummary[]): CaseSummary[] {
  return cases.filter((c) => c.source === "agent");
}

export function caseAgent(c: { actor?: string | null; source?: string | null }): string | null {
  return agentKeyFromActor(c.actor);
}

export type SourceKind = "agent" | "analytic" | "human" | "other";

export function sourceKind(source?: string | null, actor?: string | null): SourceKind {
  if (agentKeyFromActor(actor) || source === "agent") return "agent";
  if (source === "analytic" || actor?.startsWith("analytic:")) return "analytic";
  if (source === "human" || actor?.startsWith("user:") || actor?.startsWith("pack:")) return "human";
  return "other";
}
