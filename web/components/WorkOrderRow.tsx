"use client";
// Scan row for the work-orders list (selectable).
import { fmtDuration, fmtTime } from "@/lib/format";
import type { WorkOrder } from "@/lib/types";
import { AgentBadge } from "./AgentBadge";
import { StatusBadge } from "./ui";

const OPEN = new Set(["approved", "in_progress"]);

function ageLabel(w: WorkOrder, nowMs: number | null): string {
  const start = Date.parse(w.time ?? "");
  if (Number.isNaN(start)) return "";
  if (OPEN.has(w.status)) {
    if (nowMs == null) return "";
    return fmtDuration((nowMs - start) / 1000);
  }
  if (!w.closed_at) return w.status;
  const end = Date.parse(w.closed_at);
  if (Number.isNaN(end)) return w.status;
  return fmtDuration((end - start) / 1000);
}

export function WorkOrderRow({
  w,
  selected = false,
  onSelect,
  plantTime = null,
}: {
  w: WorkOrder;
  selected?: boolean;
  onSelect?: () => void;
  plantTime?: string | null;
}) {
  const nowMs = plantTime ? Date.parse(plantTime) : null;
  const age = ageLabel(w, nowMs);
  const open = OPEN.has(w.status);
  const target = w.targets[0]?.label ?? null;

  const body = (
    <>
      <div className="wo-scan-top">
        <span className={`sev sev-${w.priority}`}>{w.priority}</span>
        <StatusBadge status={w.status} />
        {w.plant && <span className="badge plant">{w.plant}</span>}
        <AgentBadge actor={w.actor} source={w.source} />
        <span className="grow" />
        <span className="muted small mono">{fmtTime(w.time)}</span>
        {age && <span className="muted small">{open ? age : `· ${age}`}</span>}
      </div>
      <div className="wo-msg">{w.title}</div>
      {target && <div className="muted small">{target}{w.targets.length > 1 ? ` +${w.targets.length - 1}` : ""}</div>}
    </>
  );

  if (onSelect) {
    return (
      <button
        type="button"
        className={`wo-row wo-scan priority-${w.priority}${open ? "" : " closed"}${selected ? " selected" : ""}`}
        onClick={onSelect}
        aria-pressed={selected}
      >
        {body}
      </button>
    );
  }

  return <article className={`wo-row wo-scan priority-${w.priority}${open ? "" : " closed"}`}>{body}</article>;
}
