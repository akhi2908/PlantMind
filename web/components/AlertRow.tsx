"use client";
// Scan row for the alerts list (selectable) or a compact row for equipment panels.
import { fmtDuration, fmtTime } from "@/lib/format";
import type { Alert } from "@/lib/types";
import { KindBadge, NodeLink, StatusBadge } from "./ui";

export type AlertPathStep = { id: string; label: string };

function ageLabel(a: Alert, nowMs: number | null): string {
  const start = Date.parse(a.time);
  if (Number.isNaN(start)) return "";
  if (a.active) {
    if (nowMs == null) return "";
    return fmtDuration((nowMs - start) / 1000);
  }
  if (!a.cleared_at) return "cleared";
  const end = Date.parse(a.cleared_at);
  if (Number.isNaN(end)) return "cleared";
  return fmtDuration((end - start) / 1000);
}

export function AlertRow({
  a,
  compact = false,
  selected = false,
  onSelect,
  plantTime = null,
}: {
  a: Alert;
  compact?: boolean;
  selected?: boolean;
  onSelect?: () => void;
  plantTime?: string | null;
}) {
  const nowMs = plantTime ? Date.parse(plantTime) : null;
  const age = ageLabel(a, nowMs);

  if (compact) {
    return (
      <div className={`alert-row kindborder-${a.kind}${a.active ? "" : " cleared"}`}>
        <div className="alert-head">
          <KindBadge kind={a.kind} />
          <span className={`sev sev-${a.severity}`}>{a.severity}</span>
          <span className="muted small">{fmtTime(a.time)}</span>
          {!a.active && <span className="muted small">cleared {fmtTime(a.cleared_at)}</span>}
        </div>
        <div className="alert-msg">{a.message}</div>
        {a.equipment && (
          <div className="alert-meta small">
            <span>
              on <NodeLink id={a.equipment.id} label={a.equipment.label} />
            </span>
            {a.case_id && (
              <span>
                opened <NodeLink id={a.case_id} label={a.case_id.replace(/^case:/, "")} />
              </span>
            )}
          </div>
        )}
      </div>
    );
  }

  const body = (
    <>
      <div className="alert-scan-top">
        <KindBadge kind={a.kind} />
        <span className={`sev sev-${a.severity}`}>{a.severity}</span>
        <StatusBadge status={a.active ? "active" : "cleared"} />
        {a.plant && <span className="badge plant">{a.plant}</span>}
        <span className="grow" />
        <span className="muted small mono">{fmtTime(a.time)}</span>
        {age && <span className="muted small">{a.active ? age : `· ${age}`}</span>}
      </div>
      <div className="alert-msg">{a.message}</div>
      {a.equipment && <div className="muted small">{a.equipment.label}</div>}
    </>
  );

  if (onSelect) {
    return (
      <button
        type="button"
        className={`alert-row alert-scan kindborder-${a.kind}${a.active ? "" : " cleared"}${selected ? " selected" : ""}`}
        onClick={onSelect}
        aria-pressed={selected}
      >
        {body}
      </button>
    );
  }

  return (
    <article className={`alert-row alert-scan kindborder-${a.kind}${a.active ? "" : " cleared"}`}>{body}</article>
  );
}
