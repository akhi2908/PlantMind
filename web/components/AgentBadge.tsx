"use client";

import { agentKeyFromActor, sourceKind } from "@/lib/agents";

/** Compact provenance chip: which agent (or analytics / human) wrote a record. */
export function AgentBadge({
  actor,
  source,
  className = "",
}: {
  actor?: string | null;
  source?: string | null;
  className?: string;
}) {
  const agent = agentKeyFromActor(actor);
  if (agent) {
    return <span className={`badge agent-badge ${className}`.trim()}>{agent}</span>;
  }
  const kind = sourceKind(source, actor);
  if (kind === "analytic") {
    return <span className={`badge agent-badge analytic ${className}`.trim()}>analytics</span>;
  }
  if (kind === "human") {
    const who = actor?.startsWith("user:") ? actor.slice(5) : actor || "human";
    return <span className={`badge agent-badge human ${className}`.trim()}>{who}</span>;
  }
  if (source) {
    return <span className={`badge muted ${className}`.trim()}>{source.replace(/_/g, " ")}</span>;
  }
  return null;
}
