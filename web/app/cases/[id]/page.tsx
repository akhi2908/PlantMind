"use client";
import Link from "next/link";
import { use } from "react";
import { useApi } from "@/lib/session";
import { enc, fmtDuration, fmtNum, fmtTime } from "@/lib/format";
import type { CaseDetail } from "@/lib/types";
import { AlertRow } from "@/components/AlertRow";
import { Trend } from "@/components/EquipmentPanel";
import { useChat } from "@/components/Chat";
import { Confidence, Loading, NodeLink, StatusBadge } from "@/components/ui";

export default function CasePage({ params }: { params: Promise<{ id: string }> }) {
  const id = decodeURIComponent(use(params).id);
  const { data, error } = useApi<CaseDetail>(`/cases/${enc(id)}`, [id]);
  const { ask } = useChat();
  if (!data) return <Loading error={error === "no such case at this plant time" ? "This case doesn't exist yet at your plant time." : error} />;
  const rl = data.remaining_life;
  const tags = Array.from(new Set(data.evidence.flatMap((a) => a.tags.map((t) => t.id))));
  const trendTags = rl ? [rl.tag_id, ...tags.filter((t) => t !== rl.tag_id)].slice(0, 3) : tags.slice(0, 3);
  const markers = data.evidence.map((a) => ({ time: a.time, label: a.message, kind: a.kind }));
  const eq = data.equipment[0];
  return (
    <div className="case-page">
      <p className="small"><Link href="/cases">← Cases</Link></p>
      <h1>{data.title} <StatusBadge status={data.status} /></h1>
      <div className="muted">
        {data.id} · <span className="badge plant">{data.plant}</span> · opened {fmtTime(data.opened_at)}
        {data.closed_at && <> · closed {fmtTime(data.closed_at)}</>} · source {data.source} · confidence{" "}
        <Confidence value={data.confidence} />
      </div>
      {data.summary && <p>{data.summary}</p>}
      <div className="row">
        {eq && (
          <button className="primary" onClick={() => ask(`What's wrong with ${eq.label} (${eq.id})? Case ${data.id} is open. Cite the trends, work orders and manuals you use.`)}>
            Ask the agent about this case
          </button>
        )}
        {eq && <Link href={`/graph?node=${enc(data.id)}`}>Show in graph</Link>}
      </div>
      <div className="grid2">
        <section className="card">
          <h3>Equipment</h3>
          {data.equipment.map((e) => <div key={e.id}><NodeLink id={e.id} label={e.label} /></div>)}
          <h3>Suspected failure modes</h3>
          {data.suspected_failure_modes.map((f) => (
            <div key={f.id}><NodeLink id={f.id} label={f.label} /> <Confidence value={f.confidence} /></div>
          ))}
          <h3>Remaining life</h3>
          {rl ? (
            <div className="small">
              {rl.hours_left != null ? (
                <div className="big">{fmtDuration(rl.hours_left * 3600)} <span className="muted small">to limit</span></div>
              ) : <div>Not trending towards the limit.</div>}
              <div>
                <NodeLink id={rl.tag_id} label={rl.tag_id.split(":")[2]} /> trending {fmtNum(rl.rate_per_day)} per day towards {fmtNum(rl.limit)}
                {rl.reaches_limit_at && <> · reaches it about {fmtTime(rl.reaches_limit_at)}</>}
              </div>
              <div className="muted">estimated {fmtTime(rl.estimated_at)} · {rl.method}</div>
            </div>
          ) : <div className="muted small">No estimate.</div>}
          <h3>Work orders and proposals</h3>
          {data.work_orders.length + data.proposals.length === 0 && <div className="muted small">None yet.</div>}
          {data.work_orders.map((w) => <div key={w.id} className="small"><NodeLink id={w.id} label={w.label} /> <StatusBadge status={w.status} /></div>)}
          {data.proposals.map((p) => <div key={p.id} className="small"><Link href="/approvals">{p.label}</Link> <StatusBadge status={p.status} /></div>)}
        </section>
        <section className="card">
          <h3>Timeline</h3>
          <ol className="timeline">
            {data.timeline.map((t, i) => (
              <li key={i} className={`tl-${t.kind}`}>
                <span className="muted small">{fmtTime(t.time)}</span> <span>{t.text}</span>
              </li>
            ))}
          </ol>
        </section>
      </div>
      <section className="card">
        <h3>Trends (evidence tags, alerts marked)</h3>
        {trendTags.length > 0 && (
          <p className="small">
            <Link href={`/graphs?tags=${trendTags.map(enc).join(",")}&hours=${24 * 7}`}>Open in Explorer</Link>
          </p>
        )}
        {trendTags.map((t) => <Trend key={t} tagId={t} hours={24 * 7} markers={markers} />)}
      </section>
      <section>
        <h3>Evidence alerts</h3>
        {data.evidence.map((a) => <AlertRow key={a.id} a={a} />)}
      </section>
    </div>
  );
}
