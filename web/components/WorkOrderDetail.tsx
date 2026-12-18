"use client";
// Detail for a selected work order: asset path, trend for target tags, history, related alerts/cases.
import Link from "next/link";
import { useMemo, useState } from "react";
import { enc, fmtDuration, fmtTime } from "@/lib/format";
import { findNode, pathOf, type HierNode } from "@/lib/hierarchy";
import { hoursBack } from "@/lib/trendWindow";
import { useApi, useSession } from "@/lib/session";
import type { Alert, CaseDetail, CaseSummary, WorkOrder } from "@/lib/types";
import { AgentBadge } from "./AgentBadge";
import { Trend } from "./EquipmentPanel";
import { KindBadge, NodeLink, StatusBadge } from "./ui";

type Tl = { time: string | null; kind: string; id: string; text: string };

const OPEN = new Set(["approved", "in_progress"]);

function localHistory(w: WorkOrder, alerts: Alert[]): Tl[] {
  const out: Tl[] = [{ time: w.time, kind: "work_order", id: w.id, text: w.title }];
  for (const a of alerts) {
    out.push({ time: a.time, kind: "alert", id: a.id, text: a.message });
    if (a.cleared_at) out.push({ time: a.cleared_at, kind: "alert_cleared", id: a.id, text: "Alert cleared" });
  }
  if (w.closed_at) {
    out.push({ time: w.closed_at, kind: "work_order_closed", id: w.id, text: w.finding || "Work order closed" });
  }
  return out.sort((x, y) => Date.parse(x.time ?? "") - Date.parse(y.time ?? ""));
}

function ageLabel(w: WorkOrder, nowMs: number | null): string {
  const start = Date.parse(w.time ?? "");
  if (Number.isNaN(start)) return "";
  if (OPEN.has(w.status)) return nowMs == null ? "" : `open ${fmtDuration((nowMs - start) / 1000)}`;
  if (!w.closed_at) return w.status;
  const end = Date.parse(w.closed_at);
  return Number.isNaN(end) ? w.status : `lasted ${fmtDuration((end - start) / 1000)}`;
}

export function WorkOrderDetail({
  w,
  roots,
  tagLabels,
  relatedAlerts,
  caseSummary,
}: {
  w: WorkOrder;
  roots: HierNode[];
  tagLabels: Record<string, string>;
  relatedAlerts: Alert[];
  caseSummary: CaseSummary | null;
}) {
  const { clock } = useSession();
  const caseDetail = useApi<CaseDetail>(w.case_id ? `/cases/${enc(w.case_id)}` : null, [w.case_id]);

  const targetEq = useMemo(() => {
    for (const t of w.targets) {
      const n = findNode(roots, t.id);
      if (n?.equipment) return n.equipment;
      if (n?.equipmentId) {
        const eq = findNode(roots, n.equipmentId)?.equipment;
        if (eq) return eq;
      }
    }
    return null;
  }, [w.targets, roots]);

  const plotTags = useMemo(() => {
    const fromTargets = w.targets.filter((t) => t.id.startsWith("tag:")).map((t) => t.id);
    if (fromTargets.length) return fromTargets;
    return (targetEq?.tags ?? []).filter((t) => !["SP", "MODE"].includes(t.role)).map((t) => t.id).slice(0, 4);
  }, [w.targets, targetEq]);

  const [tag, setTag] = useState<string | null>(plotTags[0] ?? null);
  const activeTag = tag && plotTags.includes(tag) ? tag : plotTags[0] ?? null;

  const plantNow = clock?.now ?? null;
  const window = useMemo(() => {
    if (!plantNow || !w.time) return null;
    const startMs = Date.parse(w.time) - 6 * 3600000;
    const endMs = w.closed_at ? Date.parse(w.closed_at) + 2 * 3600000 : Date.parse(plantNow);
    const start = new Date(Math.max(startMs, Date.parse(hoursBack(plantNow, 24 * 14)))).toISOString();
    const end = new Date(Math.min(endMs, Date.parse(plantNow))).toISOString();
    return { start, end };
  }, [w.time, w.closed_at, plantNow]);

  const markers = relatedAlerts.map((a) => ({
    time: a.time,
    label: a.message,
    kind: a.kind,
    severity: a.severity,
    clearedAt: a.cleared_at,
  }));

  const timeline: Tl[] =
    caseDetail.data?.timeline?.length ? caseDetail.data.timeline : localHistory(w, relatedAlerts);

  const nowMs = plantNow ? Date.parse(plantNow) : null;
  const age = ageLabel(w, nowMs);
  const primaryPath =
    w.targets.length > 0
      ? pathOf(roots, w.targets[0].id).map((n) => ({
          id: n.id,
          label: n.code && n.level === "plant" ? n.code : n.label,
        }))
      : [];

  return (
    <aside className="wo-detail" aria-label="Work order detail">
      <header className="wo-detail-head">
        <div className="wo-head">
          <span className={`sev sev-${w.priority}`}>{w.priority}</span>
          <StatusBadge status={w.status} />
          {w.plant && <span className="badge plant">{w.plant}</span>}
          {w.cost != null && <span className="muted small">est. {w.cost.toLocaleString()}</span>}
        </div>
        <h2 className="wo-detail-title">{w.title}</h2>
        {w.description && <p className="small">{w.description}</p>}
        <div className="wo-times small">
          <span>
            Created <span className="mono">{fmtTime(w.time)}</span>
          </span>
          <span>
            {OPEN.has(w.status) ? "Last change" : "Closed"}{" "}
            <span className="mono">{fmtTime(w.closed_at ?? w.time)}</span>
          </span>
          {age && <span className="muted">{age}</span>}
          <AgentBadge actor={w.actor} source={w.source} />
        </div>
        <div className="wo-detail-links small">
          {targetEq && (
            <>
              <Link href={`/graph?node=${enc(targetEq.id)}`}>Connections</Link>
              <Link href={`/plant?asset=${enc(targetEq.id)}`}>Plant</Link>
            </>
          )}
          <span className="muted mono">{w.id.replace(/^wo:/, "").replace(/^work_order:/, "")}</span>
        </div>
      </header>

      <section className="wo-detail-section">
        <h3>Assets</h3>
        {w.targets.length === 0 ? (
          <p className="muted small">No targets on this work order.</p>
        ) : (
          <>
            {primaryPath.length > 0 && (
              <div className="wo-path small">
                {primaryPath.map((step, i) => (
                  <span key={step.id}>
                    {i > 0 && <span className="wo-path-sep">›</span>}
                    <Link href={`/plant?asset=${enc(step.id)}`}>{step.label}</Link>
                  </span>
                ))}
              </div>
            )}
            <ul className="related-work-list">
              {w.targets.map((t) => (
                <li key={t.id}>
                  <NodeLink id={t.id} label={t.label} />
                  <Link href={`/plant?asset=${enc(t.id)}`} className="muted small">
                    Plot tags
                  </Link>
                </li>
              ))}
            </ul>
            {targetEq && (
              <p className="muted small">
                {targetEq.equipment_class} · criticality {targetEq.criticality} · status {targetEq.status}
              </p>
            )}
          </>
        )}
        {w.finding && (
          <p className="small">
            <strong>Finding:</strong> {w.finding}
          </p>
        )}
      </section>

      <section className="wo-detail-section">
        <h3>Trend</h3>
        {!activeTag || !window ? (
          <p className="muted small">No tags to plot for this work order&apos;s targets.</p>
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
              Window around the work order · {fmtTime(window.start)} – {fmtTime(window.end)} UTC
            </div>
            <Trend tagId={activeTag} start={window.start} end={window.end} markers={markers} height={160} />
          </>
        )}
      </section>

      <section className="wo-detail-section">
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

      <section className="wo-detail-section">
        <h3>Related alerts &amp; cases</h3>
        {!w.case_id && relatedAlerts.length === 0 ? (
          <p className="muted small">None linked.</p>
        ) : (
          <ul className="related-work-list">
            {w.case_id && (
              <li>
                <span className="muted small">Case</span>{" "}
                <NodeLink id={w.case_id} label={caseSummary?.title ?? w.case_id.replace(/^case:[^:]+:/, "")} />{" "}
                {caseSummary && <StatusBadge status={caseSummary.status} />}
                {caseSummary?.summary && <div className="muted small">{caseSummary.summary}</div>}
              </li>
            )}
            {relatedAlerts.map((a) => (
              <li key={a.id}>
                <span className="muted small">Alert</span>{" "}
                <Link href={`/alerts?id=${enc(a.id)}`}>{a.message}</Link> <KindBadge kind={a.kind} />{" "}
                <span className={`sev sev-${a.severity}`}>{a.severity}</span>
                <StatusBadge status={a.active ? "active" : "cleared"} />
              </li>
            ))}
          </ul>
        )}
      </section>
    </aside>
  );
}
