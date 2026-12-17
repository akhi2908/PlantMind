"use client";
// One alert: kind colour, where it sits in the hierarchy, what it fired on, linked case/WOs, and for
// explained alerts what explains them (operator change or a feeding plant).
import Link from "next/link";
import { enc, fmtDuration, fmtNum, fmtTime } from "@/lib/format";
import type { Alert, WorkOrder } from "@/lib/types";
import { Confidence, KindBadge, NodeLink, StatusBadge } from "./ui";

export type AlertPathStep = { id: string; label: string };

function ageLabel(a: Alert, nowMs: number | null): string {
  const start = Date.parse(a.time);
  if (Number.isNaN(start)) return "";
  if (a.active) {
    if (nowMs == null) return "";
    return `open ${fmtDuration((nowMs - start) / 1000)}`;
  }
  if (!a.cleared_at) return "cleared";
  const end = Date.parse(a.cleared_at);
  if (Number.isNaN(end)) return "cleared";
  return `lasted ${fmtDuration((end - start) / 1000)}`;
}

export function AlertRow({
  a,
  compact = false,
  path = [],
  tagLabels = {},
  workOrders = [],
  caseTitle = null,
  plantTime = null,
}: {
  a: Alert;
  compact?: boolean;
  path?: AlertPathStep[];
  tagLabels?: Record<string, string>;
  workOrders?: WorkOrder[];
  caseTitle?: string | null;
  plantTime?: string | null;
}) {
  const nowMs = plantTime ? Date.parse(plantTime) : null;
  const age = ageLabel(a, nowMs);
  const changed = a.cleared_at ?? a.time;
  return (
    <article className={`alert-row kindborder-${a.kind}${a.active ? "" : " cleared"}`}>
      <div className="alert-head">
        <KindBadge kind={a.kind} />
        <span className={`sev sev-${a.severity}`}>{a.severity}</span>
        <StatusBadge status={a.active ? "active" : "cleared"} />
        {a.plant && <span className="badge plant">{a.plant}</span>}
        <span className="grow" />
        <span className="muted small mono">{a.id.replace(/^alert:/, "")}</span>
      </div>
      <div className="alert-msg">{a.message}</div>
      {!compact && (
        <div className="alert-times small">
          <span>
            Started <span className="mono">{fmtTime(a.time)}</span>
          </span>
          <span>
            {a.active ? "Last change" : "Cleared"} <span className="mono">{fmtTime(changed)}</span>
          </span>
          {age && <span className="muted">{age}</span>}
          {a.detector && <span className="muted">via {a.detector.replace(/_/g, " ")}</span>}
        </div>
      )}
      {!compact && path.length > 0 && (
        <div className="alert-path small" aria-label="Hierarchy">
          {path.map((step, i) => (
            <span key={step.id}>
              {i > 0 && <span className="alert-path-sep">›</span>}
              <Link href={`/plant?asset=${enc(step.id)}`}>{step.label}</Link>
            </span>
          ))}
        </div>
      )}
      {!compact && (
        <div className="alert-meta small">
          {a.equipment && path.length === 0 && (
            <span>
              on <NodeLink id={a.equipment.id} label={a.equipment.label} />
            </span>
          )}
          {a.tags.length > 0 && (
            <span className="alert-tags">
              Signals{" "}
              {a.tags.map((t) => {
                const label = tagLabels[t.id] ?? t.id.replace(/^tag:[^:]+:/, "");
                const href = a.equipment
                  ? `/plant?asset=${enc(a.equipment.id)}`
                  : `/graph?node=${enc(t.id)}`;
                return (
                  <Link key={t.id} href={href} className="alert-tag" title={t.id}>
                    <span className="mono">{label}</span>
                    {t.direction && <span className="muted"> {t.direction}</span>}
                  </Link>
                );
              })}
            </span>
          )}
          {a.suggested_failure_modes.length > 0 && a.kind === "fault" && (
            <span>
              Suggests{" "}
              {a.suggested_failure_modes.map((f) => (
                <span key={f.id} className="fm">
                  <NodeLink id={f.id} label={f.label} /> <Confidence value={f.confidence} />
                </span>
              ))}
            </span>
          )}
        </div>
      )}
      {!compact && (
        <div className="alert-actions small">
          {a.equipment && (
            <>
              <Link href={`/graph?node=${enc(a.equipment.id)}`}>Graph</Link>
              <Link href={`/plant?asset=${enc(a.equipment.id)}`}>Trends</Link>
            </>
          )}
          {a.case_id && (
            <span>
              Case{" "}
              <NodeLink id={a.case_id} label={caseTitle ?? a.case_id.replace(/^case:[^:]+:/, "")} />
            </span>
          )}
          {workOrders.length > 0 && (
            <span>
              Work orders{" "}
              {workOrders.map((w) => (
                <Link key={w.id} href="/work-orders" className="nodelink" title={w.id}>
                  {w.title} <StatusBadge status={w.status} />
                </Link>
              ))}
            </span>
          )}
          {!a.case_id && workOrders.length === 0 && a.active && a.kind === "fault" && (
            <span className="muted">No case or work order yet</span>
          )}
        </div>
      )}
      {compact && a.equipment && (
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
      {a.explained_by.length > 0 && (
        <div className="explained small">
          <strong>{a.kind === "upstream" ? "Attributed to an upstream plant:" : "Explained by:"}</strong>
          <ul>
            {a.explained_by.map((x) => (
              <li key={x.id}>
                {x.kind === "operator_action" ? (
                  <>
                    operator changed <NodeLink id={x.id} label={x.label} />{" "}
                    {x.plant && <span className="badge plant">{x.plant}</span>}{" "}
                    {x.previous != null && x.value != null && (
                      <>
                        from {fmtNum(x.previous)} to {fmtNum(x.value)}{" "}
                      </>
                    )}
                  </>
                ) : (
                  <>
                    earlier alert {x.plant && <span className="badge plant">{x.plant}</span>}{" "}
                    <NodeLink id={x.id} label={x.label} />{" "}
                  </>
                )}
                {x.lag_minutes != null && <span className="muted">({x.lag_minutes} min before)</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </article>
  );
}
