"use client";
import Link from "next/link";
import { useState } from "react";
import { useApi } from "@/lib/session";
import { enc, fmtNum, fmtTime } from "@/lib/format";
import type { Alert, DocSummary, Equipment, TrendData } from "@/lib/types";
import { AlertRow } from "./AlertRow";
import { TrendChart } from "./TrendChart";
import { useChat } from "./Chat";

export function Trend({ tagId, hours = 72, markers = [] }: { tagId: string; hours?: number; markers?: { time: string; label: string; kind?: string }[] }) {
  const resample = hours > 24 * 7 ? 60 : hours > 72 ? 30 : 10;
  const { data, error } = useApi<TrendData>(`/trend?tag_id=${enc(tagId)}&hours=${hours}&resample_minutes=${resample}`);
  if (!data) return <div className="muted small">{error ?? "…"}</div>;
  return (
    <div className="trend">
      <div className="small">
        <strong>{tagId.split(":")[2]}</strong> {data.description}{" "}
        <span className="muted">· {data.baseline_hint}</span>
      </div>
      <TrendChart points={data.points} units={data.units} markers={markers} />
    </div>
  );
}

export function EquipmentPanel({ eq, onClose, initialTag = null }: { eq: Equipment; onClose: () => void; initialTag?: string | null }) {
  const { ask } = useChat();
  const values = eq.tags.filter((t) => !["SP", "MODE"].includes(t.role));
  const preset = initialTag && values.some((t) => t.id === initialTag) ? initialTag : null;
  const [tag, setTag] = useState<string | null>(preset ?? values.find((t) => t.role === "PV" || t.role === "IND")?.id ?? values[0]?.id ?? null);
  const [hours, setHours] = useState(72);
  const alerts = useApi<{ alerts: Alert[] }>(`/alerts?equipment_id=${enc(eq.id)}&hours=${24 * 14}&limit=20`, [eq.id]);
  const docs = useApi<DocSummary[]>(`/documents?node_id=${enc(eq.id)}`, [eq.id]);
  const markers = (alerts.data?.alerts ?? []).map((a) => ({ time: a.time, label: a.message, kind: a.kind }));
  return (
    <section className="card eq-panel">
      <header>
        <h3>
          {eq.label} <span className="muted">{eq.id.split(":")[2]}</span>
        </h3>
        <span className="grow" />
        <button className="ghost" onClick={onClose}>✕</button>
      </header>
      <div className="muted small">
        {eq.equipment_class} · criticality {eq.criticality} ·{" "}
        <Link href={`/graph?node=${enc(eq.id)}`}>graph</Link> ·{" "}
        <button className="link" onClick={() => ask(`What's wrong with ${eq.label} (${eq.id})? Cite the trends, alerts, work orders and manuals you use.`)}>
          ask the agent
        </button>
      </div>
      <table className="tags">
        <tbody>
          {values.map((t) => (
            <tr key={t.id} className={tag === t.id ? "sel" : ""} onClick={() => setTag(t.id)}>
              <td className="mono">{t.tag}</td>
              <td>{t.description}</td>
              <td className={`num${t.quality ? " bad" : ""}`} title={t.time ? `at ${fmtTime(t.time)}${t.quality ? " (bad quality)" : ""}` : "no data"}>
                {fmtNum(t.value ?? null, 4)}
              </td>
              <td className="muted">{t.units}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {tag && (
        <>
          <div className="row small">
            Window:{" "}
            {[6, 24, 72, 24 * 7, 24 * 30].map((h) => (
              <button key={h} className={h === hours ? "primary tiny" : "tiny"} onClick={() => setHours(h)}>
                {h < 48 ? `${h} h` : `${h / 24} d`}
              </button>
            ))}
          </div>
          <Trend tagId={tag} hours={hours} markers={markers} />
        </>
      )}
      <h4>Alerts (last 14 days)</h4>
      {alerts.data?.alerts.length === 0 && <div className="muted small">None.</div>}
      {alerts.data?.alerts.map((a) => <AlertRow key={a.id} a={a} compact />)}
      <h4>Documents</h4>
      {docs.data?.length === 0 && <div className="muted small">None linked.</div>}
      <ul className="doclist small">
        {docs.data?.map((d) => (
          <li key={d.id}>
            <Link href={`/documents/${enc(d.id)}`}>{d.title}</Link>{" "}
            <span className="muted">
              {d.doc_type} rev {d.revision ?? "–"} {d.status === "superseded" && <span className="badge status-superseded">superseded</span>}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
