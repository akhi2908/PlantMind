"use client";
// Scan row for the approvals list (selectable).
import { proposalAgent } from "@/lib/agents";
import { fmtDuration, fmtTime } from "@/lib/format";
import { kindLabel } from "@/lib/proposalTarget";
import type { Proposal } from "@/lib/types";
import { AgentBadge } from "./AgentBadge";
import { StatusBadge } from "./ui";

function ageLabel(p: Proposal, nowMs: number | null): string {
  const start = Date.parse(p.time ?? "");
  if (Number.isNaN(start)) return "";
  if (p.status === "pending") {
    if (nowMs == null) return "";
    return fmtDuration((nowMs - start) / 1000);
  }
  const end = Date.parse(p.decided_at ?? p.applied_at ?? p.expires_at ?? "");
  if (Number.isNaN(end)) return p.status;
  return fmtDuration((end - start) / 1000);
}

export function ProposalRow({
  p,
  selected = false,
  onSelect,
  plantTime = null,
  where = null,
}: {
  p: Proposal;
  selected?: boolean;
  onSelect?: () => void;
  plantTime?: string | null;
  where?: string | null;
}) {
  const nowMs = plantTime ? Date.parse(plantTime) : null;
  const age = ageLabel(p, nowMs);
  const pending = p.status === "pending";
  const who = proposalAgent(p);

  const body = (
    <>
      <div className="proposal-scan-top">
        <span className={`badge kind-proposal kind-${p.kind}`}>{kindLabel(p.kind)}</span>
        <StatusBadge status={p.status} />
        {p.plant && <span className="badge plant">{p.plant}</span>}
        <AgentBadge actor={who ? `agent:${who}` : p.actor} source={p.source} />
        <span className="grow" />
        <span className="muted small mono">{fmtTime(p.time)}</span>
        {age && <span className="muted small">{pending ? age : `· ${age}`}</span>}
      </div>
      <div className="proposal-msg">{p.title}</div>
      {where && <div className="muted small">{where}</div>}
    </>
  );

  if (onSelect) {
    return (
      <button
        type="button"
        className={`proposal-row proposal-scan kindborder-${p.kind}${pending ? "" : " settled"}${selected ? " selected" : ""}`}
        onClick={onSelect}
        aria-pressed={selected}
      >
        {body}
      </button>
    );
  }

  return <article className={`proposal-row proposal-scan kindborder-${p.kind}${pending ? "" : " settled"}`}>{body}</article>;
}
