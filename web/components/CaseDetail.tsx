"use client";
// Detail for a selected case: assets, failure modes, remaining life, trend, history, related work.
import Link from "next/link";
import { useMemo, useState } from "react";
import { enc, fmtDuration, fmtNum, fmtTime } from "@/lib/format";
import { findNode, pathOf, type HierNode } from "@/lib/hierarchy";
import { hoursBack } from "@/lib/trendWindow";
import { useApi, useSession } from "@/lib/session";
import type { CaseDetail as CaseDetailType, CaseSummary, WorkOrder } from "@/lib/types";
import { AgentBadge } from "./AgentBadge";
import { useChat } from "./Chat";
import { Trend } from "./EquipmentPanel";
import { Confidence, KindBadge, Loading, NodeLink, StatusBadge } from "./ui";

const OPEN = new Set(["open", "investigating"]);

function ageLabel(c: CaseSummary, nowMs: number | null): string {
  const start = Date.parse(c.opened_at ?? "");
  if (Number.isNaN(start)) return "";
  if (OPEN.has(c.status)) return nowMs == null ? "" : `open ${fmtDuration((nowMs - start) / 1000)}`;
  if (!c.closed_at) return c.status;
  const end = Date.parse(c.closed_at);
  return Number.isNaN(end) ? c.status : `lasted ${fmtDuration((end - start) / 1000)}`;
}

export function CaseDetail({
  summary,
  roots,
  tagLabels,
  relatedOrders,
}: {
  summary: CaseSummary;
  roots: HierNode[];
  tagLabels: Record<string, string>;
  relatedOrders: WorkOrder[];
}) {
  const { clock } = useSession();
  const { ask } = useChat();
  const detail = useApi<CaseDetailType>(`/cases/${enc(summary.id)}`, [summary.id]);
  const data = detail.data;

  const primaryEq = summary.equipment[0] ?? null;
  const eqNode = primaryEq ? findNode(roots, primaryEq.id) : null;
  const eq = eqNode?.equipment ?? null;

  const evidenceTags = useMemo(() => {
    if (!data) return [] as string[];
    return Array.from(new Set(data.evidence.flatMap((a) => a.tags.map((t) => t.id))));
  }, [data]);

  const plotTags = useMemo(() => {
    const rl = data?.remaining_life?.tag_id ?? summary.remaining_life?.tag_id ?? null;
    if (rl) return [rl, ...evidenceTags.filter((t) => t !== rl)].slice(0, 4);
    if (evidenceTags.length) return evidenceTags.slice(0, 4);
    return (eq?.tags ?? []).filter((t) => !["SP", "MODE"].includes(t.role)).map((t) => t.id).slice(0, 4);
  }, [data, summary.remaining_life, evidenceTags, eq]);

  const [tag, setTag] = useState<string | null>(null);
  const activeTag = tag && plotTags.includes(tag) ? tag : plotTags[0] ?? null;

  const plantNow = clock?.now ?? data?.plant_time ?? null;
  const window = useMemo(() => {
    if (!plantNow || !summary.opened_at) return null;
    const startMs = Date.parse(summary.opened_at) - 6 * 3600000;
    const endMs = summary.closed_at ? Date.parse(summary.closed_at) + 2 * 3600000 : Date.parse(plantNow);
    const start = new Date(Math.max(startMs, Date.parse(hoursBack(plantNow, 24 * 14)))).toISOString();
    const end = new Date(Math.min(endMs, Date.parse(plantNow))).toISOString();
    return { start, end };
  }, [summary.opened_at, summary.closed_at, plantNow]);

  const markers = (data?.evidence ?? []).map((a) => ({
    time: a.time,
    label: a.message,
    kind: a.kind,
    severity: a.severity,
    clearedAt: a.cleared_at,
  }));

  const timeline = data?.timeline ?? [];
  const nowMs = plantNow ? Date.parse(plantNow) : null;
  const age = ageLabel(summary, nowMs);
  const rl = data?.remaining_life ?? summary.remaining_life;
  const primaryPath = primaryEq
    ? pathOf(roots, primaryEq.id).map((n) => ({
        id: n.id,
        label: n.code && n.level === "plant" ? n.code : n.label,
      }))
    : [];

  const orders =
    data?.work_orders?.length
      ? data.work_orders
      : relatedOrders.map((w) => ({
          id: w.id,
          type: "work_order",
          label: w.title,
          plant: w.plant,
          time: w.time,
          status: w.status,
        }));
  const proposals = data?.proposals ?? [];

  return (
    <aside className="case-detail" aria-label="Case detail">
      <header className="case-detail-head">
        <div className="case-head">
          <StatusBadge status={summary.status} />
          {summary.plant && <span className="badge plant">{summary.plant}</span>}
          <Confidence value={summary.confidence} />
          <AgentBadge actor={summary.actor} source={summary.source} />
        </div>
        <h2 className="case-detail-title">{summary.title}</h2>
        {summary.summary && <p className="small">{summary.summary}</p>}
        <div className="case-times small">
          <span>
            Opened <span className="mono">{fmtTime(summary.opened_at)}</span>
          </span>
          <span>
            {OPEN.has(summary.status) ? "Last change" : "Closed"}{" "}
            <span className="mono">{fmtTime(summary.closed_at ?? summary.opened_at)}</span>
          </span>
          {age && <span className="muted">{age}</span>}
        </div>
        <div className="case-detail-links small">
          {primaryEq && (
            <>
              <button
                type="button"
                className="primary tiny"
                onClick={() =>
                  ask(
                    `What's wrong with ${primaryEq.label} (${primaryEq.id})? Case ${summary.id} is open. Cite the trends, work orders and manuals you use.`,
                  )
                }
              >
                Ask the agent
              </button>
              <Link href={`/graph?node=${enc(summary.id)}`}>Connections</Link>
              <Link href={`/plant?asset=${enc(primaryEq.id)}`}>Plant</Link>
            </>
          )}
          <span className="muted mono">{summary.id.replace(/^case:[^:]+:/, "").replace(/^case:/, "")}</span>
        </div>
      </header>

      <section className="case-detail-section">
        <h3>Assets</h3>
        {summary.equipment.length === 0 ? (
          <p className="muted small">No equipment linked.</p>
        ) : (
          <>
            {primaryPath.length > 0 && (
              <div className="case-path small">
                {primaryPath.map((step, i) => (
                  <span key={step.id}>
                    {i > 0 && <span className="case-path-sep">›</span>}
                    <Link href={`/plant?asset=${enc(step.id)}`}>{step.label}</Link>
                  </span>
                ))}
              </div>
            )}
            <ul className="related-work-list">
              {summary.equipment.map((e) => (
                <li key={e.id}>
                  <NodeLink id={e.id} label={e.label} />
                  <Link href={`/plant?asset=${enc(e.id)}`} className="muted small">
                    Plot tags
                  </Link>
                </li>
              ))}
            </ul>
            {eq && (
              <p className="muted small">
                {eq.equipment_class} · criticality {eq.criticality} · status {eq.status}
              </p>
            )}
          </>
        )}
      </section>

      <section className="case-detail-section">
        <h3>Suspected failure modes</h3>
        {(data?.suspected_failure_modes ?? summary.suspected_failure_modes).length === 0 ? (
          <p className="muted small">None suggested yet.</p>
        ) : (
          <ul className="related-work-list">
            {(data?.suspected_failure_modes ?? summary.suspected_failure_modes).map((f) => (
              <li key={f.id}>
                <NodeLink id={f.id} label={f.label} /> <Confidence value={f.confidence} />
              </li>
            ))}
          </ul>
        )}
        <h3 className="case-subhead">Remaining life</h3>
        {rl ? (
          <div className="small">
            {rl.hours_left != null ? (
              <div className="big">
                {fmtDuration(rl.hours_left * 3600)} <span className="muted small">to limit</span>
              </div>
            ) : (
              <div>Not trending towards the limit.</div>
            )}
            <div>
              <NodeLink id={rl.tag_id} label={rl.tag_id.split(":")[2]} /> trending {fmtNum(rl.rate_per_day)} per day
              towards {fmtNum(rl.limit)}
              {rl.reaches_limit_at && <> · reaches it about {fmtTime(rl.reaches_limit_at)}</>}
            </div>
            <div className="muted">
              estimated {fmtTime(rl.estimated_at)} · {rl.method}
            </div>
          </div>
        ) : (
          <p className="muted small">No estimate.</p>
        )}
      </section>

      <section className="case-detail-section">
        <h3>Trend</h3>
        {detail.loading && !data ? (
          <Loading />
        ) : !activeTag || !window ? (
          <p className="muted small">No tags to plot for this case yet.</p>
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
              Window around the case · {fmtTime(window.start)} – {fmtTime(window.end)} UTC
            </div>
            <Trend tagId={activeTag} start={window.start} end={window.end} markers={markers} height={160} />
          </>
        )}
      </section>

      <section className="case-detail-section">
        <h3>History</h3>
        {detail.loading && !data ? (
          <Loading />
        ) : timeline.length === 0 ? (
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

      <section className="case-detail-section">
        <h3>Related alerts &amp; work</h3>
        {!data && detail.loading ? (
          <Loading />
        ) : (data?.evidence.length ?? 0) + orders.length + proposals.length === 0 ? (
          <p className="muted small">None linked.</p>
        ) : (
          <ul className="related-work-list">
            {(data?.evidence ?? []).map((a) => (
              <li key={a.id}>
                <span className="muted small">Alert</span>{" "}
                <Link href={`/alerts?id=${enc(a.id)}`}>{a.message}</Link> <KindBadge kind={a.kind} />{" "}
                <span className={`sev sev-${a.severity}`}>{a.severity}</span>
                <StatusBadge status={a.active ? "active" : "cleared"} />
              </li>
            ))}
            {orders.map((w) => (
              <li key={w.id}>
                <span className="muted small">Work order</span>{" "}
                <Link href={`/work-orders?id=${enc(w.id)}`}>{w.label}</Link> <StatusBadge status={w.status} />
              </li>
            ))}
            {proposals.map((p) => (
              <li key={p.id}>
                <span className="muted small">Proposal</span>{" "}
                <Link href={`/approvals?id=${enc(p.id)}`}>{p.label}</Link> <StatusBadge status={p.status} />
              </li>
            ))}
          </ul>
        )}
      </section>
    </aside>
  );
}
