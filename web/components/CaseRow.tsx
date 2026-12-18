"use client";
// Scan row for the cases list (selectable).
import { fmtDuration, fmtTime } from "@/lib/format";
import type { CaseSummary } from "@/lib/types";
import { AgentBadge } from "./AgentBadge";
import { Confidence, StatusBadge } from "./ui";

const OPEN = new Set(["open", "investigating"]);

function ageLabel(c: CaseSummary, nowMs: number | null): string {
  const start = Date.parse(c.opened_at ?? "");
  if (Number.isNaN(start)) return "";
  if (OPEN.has(c.status)) {
    if (nowMs == null) return "";
    return fmtDuration((nowMs - start) / 1000);
  }
  if (!c.closed_at) return c.status;
  const end = Date.parse(c.closed_at);
  if (Number.isNaN(end)) return c.status;
  return fmtDuration((end - start) / 1000);
}

export function CaseRow({
  c,
  selected = false,
  onSelect,
  plantTime = null,
}: {
  c: CaseSummary;
  selected?: boolean;
  onSelect?: () => void;
  plantTime?: string | null;
}) {
  const nowMs = plantTime ? Date.parse(plantTime) : null;
  const age = ageLabel(c, nowMs);
  const open = OPEN.has(c.status);
  const eq = c.equipment[0]?.label ?? null;
  const fm = c.suspected_failure_modes[0] ?? null;
  const rl = c.remaining_life?.hours_left;

  const body = (
    <>
      <div className="case-scan-top">
        <StatusBadge status={c.status} />
        {c.plant && <span className="badge plant">{c.plant}</span>}
        <AgentBadge actor={c.actor} source={c.source} />
        {rl != null && open && (
          <span className={`sev${rl <= 24 ? " sev-high" : ""}`}>{Math.round(rl)} h left</span>
        )}
        <span className="grow" />
        <span className="muted small mono">{fmtTime(c.opened_at)}</span>
        {age && <span className="muted small">{open ? age : `· ${age}`}</span>}
      </div>
      <div className="case-msg">{c.title}</div>
      <div className="muted small">
        {eq}
        {c.equipment.length > 1 ? ` +${c.equipment.length - 1}` : ""}
        {fm && (
          <>
            {eq ? " · " : ""}
            {fm.label} <Confidence value={fm.confidence} />
          </>
        )}
      </div>
    </>
  );

  if (onSelect) {
    return (
      <button
        type="button"
        className={`case-row case-scan${open ? "" : " closed"}${selected ? " selected" : ""}`}
        onClick={onSelect}
        aria-pressed={selected}
      >
        {body}
      </button>
    );
  }

  return <article className={`case-row case-scan${open ? "" : " closed"}`}>{body}</article>;
}
