"use client";
// Detail for a selected alert: hierarchy, trend for fired-on tags, history, case and work orders.
import Link from "next/link";
import { useMemo, useState } from "react";
import { enc, fmtDuration, fmtNum, fmtTime } from "@/lib/format";
import { findNode, pathOf, type HierNode } from "@/lib/hierarchy";
import { useApi } from "@/lib/session";
import type { Alert, CaseDetail, CaseSummary, TimelineEvent, WorkOrder } from "@/lib/types";
import { AnalyticsTune } from "./AnalyticsTune";
import { Trend } from "./EquipmentPanel";
import { Confidence, KindBadge, NodeLink, StatusBadge } from "./ui";
import type { AlertPathStep } from "./AlertRow";

/** Hours back from plant time so the alert sits in-window. Bucketed so the /trend
 *  query stays stable across live clock polls (an end=now window was cancelling fetches). */
function trendHoursForAlert(alertTime: string, plantTime: string | null): number {
  if (!plantTime) return 72;
  const ageH = (Date.parse(plantTime) - Date.parse(alertTime)) / 3600000;
  if (Number.isNaN(ageH)) return 72;
  const raw = Math.min(24 * 14, Math.max(36, ageH + 12));
  return Math.ceil(raw / 6) * 6;
}

function alertIdLabel(id: string): string {
  return id.replace(/^alert:(?:[^:]+:)?/, "");
}

function sourceLabel(source?: string | null, actor?: string | null): string {
  if (source === "agent") {
    const name = actor?.replace(/^agent:/, "") || "agent";
    return `Agent · ${name}`;
  }
  if (source === "analytic") {
    const job = actor?.replace(/^analytic:/, "") || "analytic";
    return `Analytic · ${job.replace(/_/g, " ")}`;
  }
  if (source === "human") {
    if (actor?.startsWith("user:")) return `Operator · ${actor.slice(5)}`;
    if (actor?.startsWith("pack:")) return "Pack";
    return "Human";
  }
  if (source === "simulator") return "Simulator";
  if (source === "sensor") return "Sensor";
  return source ? source.replace(/_/g, " ") : "Unknown";
}

function localHistory(a: Alert, orders: WorkOrder[]): TimelineEvent[] {
  const out: TimelineEvent[] = [
    {
      time: a.time,
      kind: "alert",
      id: a.id,
      text: a.message,
      source: a.source,
      actor: a.actor,
      method: a.method,
      detector: a.detector,
      end_time: a.cleared_at,
    },
  ];
  for (const x of a.explained_by) {
    out.push({
      time: x.event_time,
      kind: x.kind === "operator_action" ? "proposal" : "alert",
      id: x.id,
      text:
        x.kind === "operator_action"
          ? `Operator changed ${x.label}${x.previous != null && x.value != null ? ` (${fmtNum(x.previous)} → ${fmtNum(x.value)})` : ""}`
          : `Upstream: ${x.label}`,
      source: x.kind === "operator_action" ? "human" : "analytic",
      actor: x.kind === "operator_action" ? "user:operator" : "analytic:explain",
    });
  }
  for (const w of orders) {
    out.push({
      time: w.time,
      kind: "work_order",
      id: w.id,
      text: w.title,
      source: w.source,
      actor: w.source === "agent" ? "agent:reliability" : undefined,
    });
    if (w.closed_at) {
      out.push({
        time: w.closed_at,
        kind: "work_order_closed",
        id: w.id,
        text: w.finding || "Work order closed",
        source: w.source,
      });
    }
  }
  if (a.cleared_at) {
    out.push({
      time: a.cleared_at,
      kind: "alert_cleared",
      id: a.id,
      text: "Alert cleared",
      source: a.source,
      actor: a.actor,
      method: a.method,
      detector: a.detector,
      end_time: a.cleared_at,
    });
  }
  return out.sort((x, y) => Date.parse(y.time ?? "") - Date.parse(x.time ?? ""));
}

function ageLabel(a: Alert, nowMs: number | null): string {
  const start = Date.parse(a.time);
  if (Number.isNaN(start)) return "";
  if (a.active) return nowMs == null ? "" : `open ${fmtDuration((nowMs - start) / 1000)}`;
  if (!a.cleared_at) return "cleared";
  const end = Date.parse(a.cleared_at);
  return Number.isNaN(end) ? "cleared" : `lasted ${fmtDuration((end - start) / 1000)}`;
}

function HistoryRow({
  t,
  plant,
  onEditAnalytics,
}: {
  t: TimelineEvent;
  plant: string | null;
  onEditAnalytics: (detector: string, why: string) => void;
}) {
  const isAgent = t.source === "agent" || (t.actor?.startsWith("agent:") ?? false);
  const isAnalytic = t.source === "analytic" || (t.actor?.startsWith("analytic:") ?? false);
  const detector = t.detector || (t.actor?.startsWith("analytic:") ? t.actor.slice("analytic:".length) : null);
  const showSpan = Boolean(t.kind === "alert" && (t.end_time || t.time));
  const canEdit = Boolean(isAnalytic && detector && plant && (t.kind === "alert" || t.kind === "alert_cleared"));

  return (
    <li className={`tl-${t.kind}${isAgent ? " tl-from-agent" : ""}`}>
      <div className="tl-row">
        <span className="muted mono small">{fmtTime(t.time)}</span>
        <span className={`tl-source source-${t.source ?? "unknown"}${isAgent ? " from-agent" : ""}`}>
          {sourceLabel(t.source, t.actor)}
        </span>
      </div>
      <div className="small tl-text">{t.text}</div>
      {showSpan && (
        <div className="muted small tl-span">
          Start <span className="mono">{fmtTime(t.time)}</span>
          {" → "}
          End <span className="mono">{fmtTime(t.end_time)}</span>
          {!t.end_time && " (open)"}
        </div>
      )}
      {isAnalytic && detector && (t.kind === "alert" || t.kind === "alert_cleared") && (
        <div className="tl-analytics small">
          <span>
            Analytics <span className="mono">{detector.replace(/_/g, " ")}</span>
            {t.method ? <span className="muted"> · {t.method}</span> : null}
          </span>
          {t.kind === "alert" && <span className="muted">Why: {t.text}</span>}
          {canEdit && (
            <button
              type="button"
              className="link tiny"
              onClick={() => onEditAnalytics(detector, t.kind === "alert" ? t.text : detector)}
            >
              Edit analytics
            </button>
          )}
        </div>
      )}
      {isAgent && (
        <div className="tl-agent-flag small">Came from an agent{t.actor ? ` (${t.actor.replace(/^agent:/, "")})` : ""}</div>
      )}
    </li>
  );
}

export function AlertDetail({
  a,
  path,
  tagLabels,
  workOrders,
  caseSummary,
  roots,
  plantTime = null,
}: {
  a: Alert;
  path: AlertPathStep[];
  tagLabels: Record<string, string>;
  workOrders: WorkOrder[];
  caseSummary: CaseSummary | null;
  roots: HierNode[];
  plantTime?: string | null;
}) {
  const caseDetail = useApi<CaseDetail>(a.case_id ? `/cases/${enc(a.case_id)}` : null, [a.case_id]);
  const eqNode = a.equipment ? findNode(roots, a.equipment.id) : null;
  const eq = eqNode?.equipment ?? null;
  const tagIds = a.tags.map((t) => t.id);
  const fallbackTags = eq?.tags.map((t) => t.id) ?? [];
  const plotTags = tagIds.length ? tagIds : fallbackTags.slice(0, 2);
  const [tag, setTag] = useState<string | null>(plotTags[0] ?? null);
  const activeTag = tag && plotTags.includes(tag) ? tag : plotTags[0] ?? null;
  const hours = useMemo(() => trendHoursForAlert(a.time, plantTime), [a.time, plantTime]);
  const [tune, setTune] = useState<{ detector: string; why: string } | null>(null);

  const noteSource = sourceLabel(a.source, a.actor);
  const markers = [
    {
      time: a.time,
      label: a.message,
      kind: a.kind,
      severity: a.severity,
      clearedAt: a.cleared_at,
      source: noteSource,
    },
  ];

  // Newest first (top of the list). Case API returns oldest-first; reverse for display.
  const timeline: TimelineEvent[] = (
    caseDetail.data?.timeline?.length
      ? [...caseDetail.data.timeline].sort(
          (x, y) => Date.parse(y.time ?? "") - Date.parse(x.time ?? ""),
        )
      : localHistory(a, workOrders)
  );

  const nowMs = plantTime ? Date.parse(plantTime) : null;
  const age = ageLabel(a, nowMs);
  const crumb = a.equipment ? pathOf(roots, a.equipment.id) : [];
  const shortId = alertIdLabel(a.id);

  return (
    <aside className="alert-detail" aria-label="Alert detail">
      <header className="alert-detail-head">
        <div className="alert-id-top" title={a.id}>
          <span className="alert-id-mark" aria-hidden />
          <span className="mono alert-id-value">{shortId}</span>
        </div>
        <div className="alert-head">
          <KindBadge kind={a.kind} />
          <span className={`sev sev-${a.severity}`}>{a.severity}</span>
          <StatusBadge status={a.active ? "active" : "cleared"} />
          {a.plant && <span className="badge plant">{a.plant}</span>}
          {(a.source === "agent" || a.actor?.startsWith("agent:")) && (
            <span className="badge source-agent">Agent</span>
          )}
        </div>
        <h2 className="alert-detail-title">{a.message}</h2>
        <div className="alert-times small">
          <span>
            Started <span className="mono">{fmtTime(a.time)}</span>
          </span>
          <span>
            {a.active ? "Last change" : "Cleared"} <span className="mono">{fmtTime(a.cleared_at ?? a.time)}</span>
          </span>
          {age && <span className="muted">{age}</span>}
        </div>
        <div className="alert-provenance small">
          <span>
            Source <strong>{noteSource}</strong>
          </span>
          {a.detector && (
            <span>
              Analytics <span className="mono">{a.detector.replace(/_/g, " ")}</span>
              {a.method ? <span className="muted"> · {a.method}</span> : null}
            </span>
          )}
          {a.plant && a.detector && (
            <button
              type="button"
              className="link tiny"
              onClick={() => setTune({ detector: a.detector, why: a.message })}
            >
              Edit analytics
            </button>
          )}
        </div>
        <div className="alert-detail-links small">
          {a.equipment && (
            <>
              <Link href={`/graph?node=${enc(a.equipment.id)}`}>Connections</Link>
              <Link href={`/plant?asset=${enc(a.equipment.id)}`}>Plant</Link>
            </>
          )}
        </div>
      </header>

      {tune && a.plant && (
        <AnalyticsTune
          plant={a.plant}
          detector={tune.detector}
          why={tune.why}
          onClose={() => setTune(null)}
        />
      )}

      <section className="alert-detail-section">
        <h3>Asset</h3>
        {(path.length > 0 || crumb.length > 0) ? (
          <div className="alert-path small">
            {(path.length ? path : crumb.map((n) => ({ id: n.id, label: n.code && n.level === "plant" ? n.code : n.label }))).map(
              (step, i) => (
                <span key={step.id}>
                  {i > 0 && <span className="alert-path-sep">›</span>}
                  <Link href={`/plant?asset=${enc(step.id)}`}>{step.label}</Link>
                </span>
              ),
            )}
          </div>
        ) : (
          <p className="muted small">No equipment linked on this alert.</p>
        )}
        {eq && (
          <p className="muted small">
            {eq.equipment_class} · criticality {eq.criticality} · status {eq.status}
          </p>
        )}
        {a.suggested_failure_modes.length > 0 && a.kind === "fault" && (
          <p className="small">
            Suggests{" "}
            {a.suggested_failure_modes.map((f) => (
              <span key={f.id} className="fm">
                <NodeLink id={f.id} label={f.label} /> <Confidence value={f.confidence} />
              </span>
            ))}
          </p>
        )}
        {a.explained_by.length > 0 && (
          <div className="explained small">
            <strong>{a.kind === "upstream" ? "Attributed upstream:" : "Explained by:"}</strong>
            <ul>
              {a.explained_by.map((x) => (
                <li key={x.id}>
                  {x.kind === "operator_action" ? (
                    <>
                      operator changed <NodeLink id={x.id} label={x.label} />{" "}
                      {x.previous != null && x.value != null && (
                        <>
                          from {fmtNum(x.previous)} to {fmtNum(x.value)}{" "}
                        </>
                      )}
                    </>
                  ) : (
                    <>
                      earlier alert <NodeLink id={x.id} label={x.label} />{" "}
                    </>
                  )}
                  {x.lag_minutes != null && <span className="muted">({x.lag_minutes} min before)</span>}
                </li>
              ))}
            </ul>
          </div>
        )}
      </section>

      <section className="alert-detail-section">
        <h3>Trend</h3>
        {!activeTag ? (
          <p className="muted small">No fired-on tags to plot for this alert.</p>
        ) : (
          <>
            {plotTags.length > 1 && (
              <div className="row small">
                {plotTags.map((id) => (
                  <button
                    key={id}
                    type="button"
                    className={activeTag === id ? "primary tiny" : "tiny"}
                    onClick={() => setTag(id)}
                  >
                    {tagLabels[id] ?? id.replace(/^tag:[^:]+:/, "")}
                  </button>
                ))}
              </div>
            )}
            <div className="muted small">Last {hours} h at plant time (includes this alert)</div>
            <Trend key={`${a.id}:${activeTag}:${hours}`} tagId={activeTag} hours={hours} markers={markers} height={160} />
            <div className="alert-note-band-caption small" aria-label="Alert note span">
              <span className="note-band-swatch" aria-hidden />
              <span>
                Note · <strong>{noteSource}</strong>
                {" · "}
                start <span className="mono">{fmtTime(a.time)}</span>
                {" → "}
                end <span className="mono">{fmtTime(a.cleared_at)}</span>
                {a.active && <span className="muted"> (still open)</span>}
              </span>
            </div>
          </>
        )}
      </section>

      <section className="alert-detail-section">
        <h3>History</h3>
        {timeline.length === 0 ? (
          <p className="muted small">No timeline events yet.</p>
        ) : (
          <ul className="timeline timeline-directed" aria-label="History timeline, newest at the top">
            <li className="tl-cap tl-cap-top" aria-hidden="true">
              <span className="mono">{fmtTime(plantTime)}</span> last updated
            </li>
            {timeline.map((t, i) => (
              <HistoryRow
                key={`${t.id}-${t.kind}-${i}`}
                t={t}
                plant={a.plant}
                onEditAnalytics={(detector, why) => setTune({ detector, why })}
              />
            ))}
            <li className="tl-cap tl-cap-bottom" aria-hidden="true">
              <span className="tl-cap-arrow" />
              end of history
            </li>
          </ul>
        )}
      </section>

      <section className="alert-detail-section">
        <h3>Related work</h3>
        {!a.case_id && workOrders.length === 0 ? (
          <p className="muted small">
            {a.active && a.kind === "fault" ? "No case or work order yet." : "None linked."}
          </p>
        ) : (
          <ul className="related-work-list">
            {a.case_id && (
              <li>
                <span className="muted small">Case</span>{" "}
                <NodeLink id={a.case_id} label={caseSummary?.title ?? a.case_id.replace(/^case:[^:]+:/, "")} />{" "}
                {caseSummary && <StatusBadge status={caseSummary.status} />}
                {caseSummary?.source === "agent" && <span className="badge source-agent">Agent</span>}
                {caseSummary?.summary && <div className="muted small">{caseSummary.summary}</div>}
              </li>
            )}
            {workOrders.map((w) => (
              <li key={w.id}>
                <span className="muted small">WO</span>{" "}
                <Link href="/work-orders">{w.title}</Link> <StatusBadge status={w.status} />
                {w.source === "agent" && <span className="badge source-agent">Agent</span>}
                <span className="muted small"> · {w.priority}</span>
                {w.finding && <div className="muted small">{w.finding}</div>}
              </li>
            ))}
          </ul>
        )}
      </section>
    </aside>
  );
}
