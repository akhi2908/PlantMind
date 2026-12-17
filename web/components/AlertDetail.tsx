"use client";
// Detail for a selected alert: hierarchy, trend for fired-on tags, history, case and work orders.
import Link from "next/link";
import { useMemo, useState } from "react";
import { enc, fmtDuration, fmtNum, fmtTime } from "@/lib/format";
import { findNode, pathOf, type HierNode } from "@/lib/hierarchy";
import { hoursBack } from "@/lib/trendWindow";
import { useApi, useSession } from "@/lib/session";
import type { Alert, CaseDetail, CaseSummary, WorkOrder } from "@/lib/types";
import { Trend } from "./EquipmentPanel";
import { Confidence, KindBadge, NodeLink, StatusBadge } from "./ui";
import type { AlertPathStep } from "./AlertRow";

type Tl = { time: string | null; kind: string; id: string; text: string };

function localHistory(a: Alert, orders: WorkOrder[]): Tl[] {
  const out: Tl[] = [{ time: a.time, kind: "alert", id: a.id, text: a.message }];
  for (const x of a.explained_by) {
    out.push({
      time: x.event_time,
      kind: x.kind === "operator_action" ? "proposal" : "alert",
      id: x.id,
      text:
        x.kind === "operator_action"
          ? `Operator changed ${x.label}${x.previous != null && x.value != null ? ` (${fmtNum(x.previous)} → ${fmtNum(x.value)})` : ""}`
          : `Upstream: ${x.label}`,
    });
  }
  for (const w of orders) {
    out.push({ time: w.time, kind: "work_order", id: w.id, text: w.title });
    if (w.closed_at) out.push({ time: w.closed_at, kind: "work_order_closed", id: w.id, text: w.finding || "Work order closed" });
  }
  if (a.cleared_at) out.push({ time: a.cleared_at, kind: "alert_cleared", id: a.id, text: "Alert cleared" });
  return out.sort((x, y) => Date.parse(x.time ?? "") - Date.parse(y.time ?? ""));
}

function ageLabel(a: Alert, nowMs: number | null): string {
  const start = Date.parse(a.time);
  if (Number.isNaN(start)) return "";
  if (a.active) return nowMs == null ? "" : `open ${fmtDuration((nowMs - start) / 1000)}`;
  if (!a.cleared_at) return "cleared";
  const end = Date.parse(a.cleared_at);
  return Number.isNaN(end) ? "cleared" : `lasted ${fmtDuration((end - start) / 1000)}`;
}

export function AlertDetail({
  a,
  path,
  tagLabels,
  workOrders,
  caseSummary,
  roots,
}: {
  a: Alert;
  path: AlertPathStep[];
  tagLabels: Record<string, string>;
  workOrders: WorkOrder[];
  caseSummary: CaseSummary | null;
  roots: HierNode[];
}) {
  const { clock } = useSession();
  const caseDetail = useApi<CaseDetail>(a.case_id ? `/cases/${enc(a.case_id)}` : null, [a.case_id]);
  const eqNode = a.equipment ? findNode(roots, a.equipment.id) : null;
  const eq = eqNode?.equipment ?? null;
  const tagIds = a.tags.map((t) => t.id);
  const fallbackTags = eq?.tags.map((t) => t.id) ?? [];
  const plotTags = tagIds.length ? tagIds : fallbackTags.slice(0, 2);
  const [tag, setTag] = useState<string | null>(plotTags[0] ?? null);
  const activeTag = tag && plotTags.includes(tag) ? tag : plotTags[0] ?? null;

  const plantNow = clock?.now ?? null;
  const window = useMemo(() => {
    if (!plantNow) return null;
    const startMs = Date.parse(a.time) - 6 * 3600000;
    const endMs = a.cleared_at ? Date.parse(a.cleared_at) + 2 * 3600000 : Date.parse(plantNow);
    const start = new Date(Math.max(startMs, Date.parse(hoursBack(plantNow, 24 * 14)))).toISOString();
    const end = new Date(Math.min(endMs, Date.parse(plantNow))).toISOString();
    return { start, end };
  }, [a.time, a.cleared_at, plantNow]);

  const markers = [
    { time: a.time, label: a.message, kind: a.kind, severity: a.severity, clearedAt: a.cleared_at },
  ];

  const timeline: Tl[] =
    caseDetail.data?.timeline?.length
      ? caseDetail.data.timeline
      : localHistory(a, workOrders);

  const nowMs = plantNow ? Date.parse(plantNow) : null;
  const age = ageLabel(a, nowMs);
  const crumb = a.equipment ? pathOf(roots, a.equipment.id) : [];

  return (
    <aside className="alert-detail" aria-label="Alert detail">
      <header className="alert-detail-head">
        <div className="alert-head">
          <KindBadge kind={a.kind} />
          <span className={`sev sev-${a.severity}`}>{a.severity}</span>
          <StatusBadge status={a.active ? "active" : "cleared"} />
          {a.plant && <span className="badge plant">{a.plant}</span>}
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
          {a.detector && <span className="muted">via {a.detector.replace(/_/g, " ")}</span>}
        </div>
        <div className="alert-detail-links small">
          {a.equipment && (
            <>
              <Link href={`/graph?node=${enc(a.equipment.id)}`}>Graph</Link>
              <Link href={`/plant?asset=${enc(a.equipment.id)}`}>Plant</Link>
            </>
          )}
          <span className="muted mono">{a.id.replace(/^alert:/, "")}</span>
        </div>
      </header>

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
        {!activeTag || !window ? (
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
            <div className="muted small">
              Window around the alert · {fmtTime(window.start)} – {fmtTime(window.end)} UTC
            </div>
            <Trend tagId={activeTag} start={window.start} end={window.end} markers={markers} height={160} />
          </>
        )}
      </section>

      <section className="alert-detail-section">
        <h3>History</h3>
        {timeline.length === 0 ? (
          <p className="muted small">No timeline events yet.</p>
        ) : (
          <ul className="timeline">
            {timeline.map((t, i) => (
              <li key={`${t.id}-${t.kind}-${i}`} className={`tl-${t.kind}`}>
                <span className="muted mono small">{fmtTime(t.time)}</span>{" "}
                <span className="small">{t.text}</span>
              </li>
            ))}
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
                {caseSummary?.summary && <div className="muted small">{caseSummary.summary}</div>}
              </li>
            )}
            {workOrders.map((w) => (
              <li key={w.id}>
                <span className="muted small">WO</span>{" "}
                <Link href="/work-orders">{w.title}</Link> <StatusBadge status={w.status} />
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
