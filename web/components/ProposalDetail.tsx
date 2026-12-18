"use client";
// Detail for a selected proposal: asset path, change, history, and linked case / WO / alerts.
import Link from "next/link";
import { useMemo, useState } from "react";
import { enc, fmtDuration, fmtNum, fmtTime } from "@/lib/format";
import { findNode, pathOf, type HierNode } from "@/lib/hierarchy";
import { kindLabel, type ProposalTarget } from "@/lib/proposalTarget";
import { hoursBack } from "@/lib/trendWindow";
import { useApi, useSession } from "@/lib/session";
import { proposalAgent } from "@/lib/agents";
import type { Alert, CaseDetail, CaseSummary, Proposal, WorkOrder } from "@/lib/types";
import { AgentBadge } from "./AgentBadge";
import { Trend } from "./EquipmentPanel";
import { Confidence, NodeLink, StatusBadge } from "./ui";

type PathStep = { id: string; label: string };
type Tl = { time: string | null; kind: string; id: string; text: string };

function localHistory(p: Proposal, caseDetail: CaseDetail | null, orders: WorkOrder[]): Tl[] {
  const out: Tl[] = [{ time: p.time, kind: "proposal", id: p.id, text: `Proposed: ${p.title}` }];
  if (caseDetail?.timeline?.length) {
    for (const t of caseDetail.timeline) out.push({ time: t.time, kind: t.kind, id: t.id, text: t.text });
  }
  if (p.decided_at) {
    out.push({
      time: p.decided_at,
      kind: p.status === "rejected" ? "proposal" : "proposal",
      id: p.id,
      text: `${p.status} by ${p.decided_by ?? "–"}`,
    });
  }
  if (p.status === "expired" && p.expires_at) {
    out.push({ time: p.expires_at, kind: "proposal", id: p.id, text: "Expired without a decision" });
  }
  for (const w of orders) {
    out.push({ time: w.time, kind: "work_order", id: w.id, text: w.title });
    if (w.closed_at) out.push({ time: w.closed_at, kind: "work_order_closed", id: w.id, text: w.finding || "Work order closed" });
  }
  if (p.applied_at) {
    out.push({
      time: p.applied_at,
      kind: "proposal",
      id: p.id,
      text: p.attributes?.log || "Applied at the plant",
    });
  }
  const seen = new Set<string>();
  return out
    .filter((t) => {
      const k = `${t.id}|${t.kind}|${t.time}|${t.text}`;
      if (seen.has(k)) return false;
      seen.add(k);
      return true;
    })
    .sort((a, b) => Date.parse(a.time ?? "") - Date.parse(b.time ?? ""));
}

function ageLabel(p: Proposal, nowMs: number | null): string {
  const start = Date.parse(p.time ?? "");
  if (Number.isNaN(start)) return "";
  if (p.status === "pending") {
    if (nowMs == null) return "";
    return `open ${fmtDuration((nowMs - start) / 1000)}`;
  }
  const end = Date.parse(p.decided_at ?? p.applied_at ?? p.expires_at ?? "");
  if (Number.isNaN(end)) return p.status;
  return `${p.status} after ${fmtDuration((end - start) / 1000)}`;
}

function ChangeBlock({ p }: { p: Proposal }) {
  const payload = p.payload ?? {};
  if (p.kind === "setpoint_change") {
    const tag = typeof payload.tag_id === "string" ? payload.tag_id : null;
    const units = typeof payload.units === "string" ? payload.units : "";
    const current = typeof payload.current === "number" ? payload.current : null;
    const value = typeof payload.value === "number" ? payload.value : null;
    return (
      <div className="change-block">
        <div className="small">
          Tag{" "}
          {tag ? <NodeLink id={tag} label={tag.replace(/^tag:[^:]+:/, "")} /> : <span className="muted">–</span>}
          {units && <span className="muted"> · {units}</span>}
        </div>
        <div className="change-values">
          <span className="muted small">from</span> <strong className="mono">{fmtNum(current)}</strong>
          <span className="muted small">→</span> <strong className="mono">{fmtNum(value)}</strong>
          {units && <span className="muted small">{units}</span>}
        </div>
      </div>
    );
  }
  if (p.kind === "work_order") {
    const eq = typeof payload.equipment_id === "string" ? payload.equipment_id : null;
    const priority = typeof payload.priority === "string" ? payload.priority : null;
    const description = typeof payload.description === "string" ? payload.description : null;
    return (
      <div className="change-block">
        <div className="small">
          On {eq ? <NodeLink id={eq} label={eq.replace(/^[^:]+:[^:]+:/, "")} /> : <span className="muted">equipment</span>}
          {priority && (
            <>
              {" "}
              · priority <span className={`sev sev-${priority}`}>{priority}</span>
            </>
          )}
        </div>
        {description && <p className="small muted">{description}</p>}
      </div>
    );
  }
  if (p.kind === "schedule_change") {
    const change =
      payload.change && typeof payload.change === "object" ? (payload.change as Record<string, unknown>) : payload;
    const item = typeof change.item === "string" ? change.item : null;
    const from = typeof change.from === "string" ? change.from : null;
    const to = typeof change.to === "string" ? change.to : null;
    return (
      <div className="change-block">
        {item && <div className="small">{item}</div>}
        <div className="change-values small">
          {from && (
            <>
              <span className="muted">from</span> <span className="mono">{fmtTime(from)}</span>
            </>
          )}
          {to && (
            <>
              <span className="muted">to</span> <span className="mono">{fmtTime(to)}</span>
            </>
          )}
        </div>
        {!item && !from && !to && Object.keys(payload).length > 0 && (
          <pre className="payload">{JSON.stringify(payload, null, 2)}</pre>
        )}
      </div>
    );
  }
  if (Object.keys(payload).length === 0) return <p className="muted small">No payload on this proposal.</p>;
  return <pre className="payload">{JSON.stringify(payload, null, 2)}</pre>;
}

function DecideForm({ p, canDecide, onDone }: { p: Proposal; canDecide: boolean; onDone: () => void }) {
  const { api } = useSession();
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  if (p.status !== "pending") return null;
  if (!canDecide) return <p className="muted small">Only approvers can approve or reject.</p>;
  const decide = async (decision: "approve" | "reject") => {
    setBusy(true);
    setErr(null);
    try {
      await api(`/proposals/${enc(p.id)}/decision`, {
        method: "POST",
        body: JSON.stringify({ decision, note: note || null }),
      });
      onDone();
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="proposal-decide">
      <input value={note} onChange={(e) => setNote(e.target.value)} placeholder="Note (optional)" />
      <button type="button" className="primary" disabled={busy} onClick={() => decide("approve")}>
        Approve
      </button>
      <button type="button" className="danger" disabled={busy} onClick={() => decide("reject")}>
        Reject
      </button>
      {err && <div className="error small">{err}</div>}
    </div>
  );
}

export function ProposalDetail({
  p,
  path,
  target,
  workOrder,
  relatedOrders,
  relatedAlerts,
  caseSummary,
  roots,
  canDecide,
  onDone,
}: {
  p: Proposal;
  path: PathStep[];
  target: ProposalTarget;
  workOrder: WorkOrder | null;
  relatedOrders: WorkOrder[];
  relatedAlerts: Alert[];
  caseSummary: CaseSummary | null;
  roots: HierNode[];
  canDecide: boolean;
  onDone: () => void;
}) {
  const { clock } = useSession();
  const caseDetail = useApi<CaseDetail>(p.case_id ? `/cases/${enc(p.case_id)}` : null, [p.case_id]);
  const eqNode = target.equipmentId ? findNode(roots, target.equipmentId) : null;
  const eq = eqNode?.equipment ?? null;
  const tagId = target.tagId;
  const plantNow = clock?.now ?? null;

  const window = useMemo(() => {
    if (!plantNow || !tagId) return null;
    const startMs = Date.parse(p.time ?? plantNow) - 6 * 3600000;
    const endMs = p.applied_at || p.decided_at ? Date.parse(p.applied_at ?? p.decided_at!) + 2 * 3600000 : Date.parse(plantNow);
    const start = new Date(Math.max(startMs, Date.parse(hoursBack(plantNow, 24 * 14)))).toISOString();
    const end = new Date(Math.min(endMs, Date.parse(plantNow))).toISOString();
    return { start, end };
  }, [p.time, p.applied_at, p.decided_at, plantNow, tagId]);

  const markers = [{ time: p.time ?? "", label: p.title, kind: "proposal" }];
  const timeline = localHistory(p, caseDetail.data ?? null, relatedOrders);
  const nowMs = plantNow ? Date.parse(plantNow) : null;
  const age = ageLabel(p, nowMs);
  const crumb = target.equipmentId ? pathOf(roots, target.equipmentId) : tagId ? pathOf(roots, tagId) : [];
  const who = proposalAgent(p);

  return (
    <aside className="proposal-detail" aria-label="Proposal detail">
      <header className="proposal-detail-head">
        <div className="alert-head">
          <span className={`badge kind-proposal kind-${p.kind}`}>{kindLabel(p.kind)}</span>
          <StatusBadge status={p.status} />
          {(target.plant || p.plant) && <span className="badge plant">{target.plant ?? p.plant}</span>}
          <AgentBadge actor={who ? `agent:${who}` : p.actor} source={p.source} />
          <Confidence value={p.confidence} />
        </div>
        <h2 className="proposal-detail-title">{p.title}</h2>
        <p className="proposal-reason">{p.reason}</p>
        <div className="alert-times small">
          <span>
            Proposed <span className="mono">{fmtTime(p.time)}</span>
          </span>
          {p.expires_at && p.status === "pending" && (
            <span>
              Expires <span className="mono">{fmtTime(p.expires_at)}</span>
            </span>
          )}
          {p.decided_at && (
            <span>
              Decided <span className="mono">{fmtTime(p.decided_at)}</span>
            </span>
          )}
          {age && <span className="muted">{age}</span>}
          {p.requested_by && !who && <span className="muted">by {p.requested_by}</span>}
        </div>
        <div className="alert-detail-links small">
          {target.equipmentId && (
            <>
              <Link href={`/graph?node=${enc(target.equipmentId)}`}>Connections</Link>
              <Link href={`/plant?asset=${enc(target.equipmentId)}`}>Plant</Link>
            </>
          )}
          {p.estimated_cost != null && (
            <span className="muted">est. cost {p.estimated_cost.toLocaleString()}</span>
          )}
          <span className="muted mono">{p.id.replace(/^prop:/, "")}</span>
        </div>
      </header>

      <section className="alert-detail-section">
        <h3>Asset</h3>
        {path.length > 0 || crumb.length > 0 ? (
          <div className="alert-path small">
            {(path.length
              ? path
              : crumb.map((n) => ({ id: n.id, label: n.code && n.level === "plant" ? n.code : n.label }))
            ).map((step, i) => (
              <span key={step.id}>
                {i > 0 && <span className="alert-path-sep">›</span>}
                <Link href={`/plant?asset=${enc(step.id)}`}>{step.label}</Link>
              </span>
            ))}
          </div>
        ) : (
          <p className="muted small">No equipment linked on this proposal.</p>
        )}
        {eq && (
          <p className="muted small">
            {eq.equipment_class} · criticality {eq.criticality} · status {eq.status}
          </p>
        )}
        {tagId && (
          <p className="small">
            Tag <NodeLink id={tagId} label={tagId.replace(/^tag:[^:]+:/, "")} />
          </p>
        )}
      </section>

      <section className="alert-detail-section">
        <h3>Change</h3>
        <ChangeBlock p={p} />
      </section>

      {tagId && (
        <section className="alert-detail-section">
          <h3>Trend</h3>
          {!window ? (
            <p className="muted small">No plant clock for a trend window.</p>
          ) : (
            <>
              <div className="muted small">
                Window around the proposal · {fmtTime(window.start)} – {fmtTime(window.end)} UTC
              </div>
              <Trend tagId={tagId} start={window.start} end={window.end} markers={markers} height={160} />
            </>
          )}
        </section>
      )}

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
        <h3>Related</h3>
        {!p.case_id && !workOrder && relatedOrders.length === 0 && relatedAlerts.length === 0 ? (
          <p className="muted small">None linked yet.</p>
        ) : (
          <ul className="related-work-list">
            {p.case_id && (
              <li>
                <span className="muted small">Case</span>{" "}
                <NodeLink id={p.case_id} label={caseSummary?.title ?? p.case_id.replace(/^case:[^:]+:/, "")} />{" "}
                {caseSummary && <StatusBadge status={caseSummary.status} />}
                {caseSummary?.summary && <div className="muted small">{caseSummary.summary}</div>}
              </li>
            )}
            {workOrder && (
              <li>
                <span className="muted small">Became WO</span>{" "}
                <Link href="/work-orders">{workOrder.title}</Link> <StatusBadge status={workOrder.status} />
                <span className="muted small"> · {workOrder.priority}</span>
              </li>
            )}
            {relatedOrders
              .filter((w) => w.id !== workOrder?.id)
              .map((w) => (
                <li key={w.id}>
                  <span className="muted small">WO</span>{" "}
                  <Link href="/work-orders">{w.title}</Link> <StatusBadge status={w.status} />
                  <span className="muted small"> · {w.priority}</span>
                </li>
              ))}
            {relatedAlerts.map((a) => (
              <li key={a.id}>
                <span className="muted small">Alert</span>{" "}
                <Link href={`/alerts?id=${enc(a.id)}`}>{a.message}</Link>{" "}
                <StatusBadge status={a.active ? "active" : "cleared"} />
                <span className={`sev sev-${a.severity}`}> {a.severity}</span>
              </li>
            ))}
          </ul>
        )}
        {p.decided_by && (
          <p className="small muted">
            Decided by {p.decided_by}
            {p.decided_at && <> at {fmtTime(p.decided_at)}</>}
          </p>
        )}
        {(p.status === "approved" || p.status === "applied") && p.attributes?.log && (
          <p className={`small${p.attributes.plant === "rejected" ? " error" : ""}`}>
            {p.attributes.log}
            {p.applied_at && <> at {fmtTime(p.applied_at)}</>}
          </p>
        )}
      </section>

      <section className="alert-detail-section">
        <h3>Decision</h3>
        <DecideForm p={p} canDecide={canDecide} onDone={onDone} />
      </section>
    </aside>
  );
}
