"use client";
import Link from "next/link";
import { useState } from "react";
import { useApi, useSession } from "@/lib/session";
import { enc, fmtNum, fmtTime } from "@/lib/format";
import { alertOverlaps, fromUtcInput, hoursBack, PRESETS, spanHours, trendPath } from "@/lib/trendWindow";
import type { Alert, DocSummary, Equipment, TrendData } from "@/lib/types";
import { AlertRow } from "./AlertRow";
import { TrendChart } from "./TrendChart";
import { useChat } from "./Chat";

export function Trend({
  tagId,
  hours = 72,
  start = null,
  end = null,
  markers = [],
  height = 120,
}: {
  tagId: string;
  hours?: number;
  start?: string | null;
  end?: string | null;
  markers?: { time: string; label: string; kind?: string; severity?: string; clearedAt?: string | null }[];
  height?: number;
}) {
  const path = start ? trendPath(tagId, { start, end: end ?? undefined }) : trendPath(tagId, { hours });
  const { data, error } = useApi<TrendData>(path);
  if (!data) return <div className="muted small">{error ?? "…"}</div>;
  return (
    <div className="trend">
      <div className="small">
        <strong>{tagId.split(":")[2]}</strong> {data.description}{" "}
        <span className="muted">· {data.baseline_hint}</span>
      </div>
      <TrendChart points={data.points} units={data.units} markers={markers} height={height} />
    </div>
  );
}

export function EquipmentPanel({ eq, onClose, initialTag = null }: { eq: Equipment; onClose: () => void; initialTag?: string | null }) {
  const { ask } = useChat();
  const values = eq.tags.filter((t) => !["SP", "MODE"].includes(t.role));
  const preset = initialTag && values.some((t) => t.id === initialTag) ? initialTag : null;
  const { clock } = useSession();
  const [tag, setTag] = useState<string | null>(preset ?? values.find((t) => t.role === "PV" || t.role === "IND")?.id ?? values[0]?.id ?? null);
  const [hours, setHours] = useState<number | "all">(72);
  const [custom, setCustom] = useState<{ start: string; end: string } | null>(null);
  const [draftStart, setDraftStart] = useState("");
  const [draftEnd, setDraftEnd] = useState("");
  const [rangeError, setRangeError] = useState<string | null>(null);
  const [showAlerts, setShowAlerts] = useState(true);
  const alerts = useApi<{ alerts: Alert[] }>(`/alerts?equipment_id=${enc(eq.id)}&hours=${24 * 14}&limit=20`, [eq.id]);
  const plotAlerts = useApi<{ alerts: Alert[] }>(`/alerts?equipment_id=${enc(eq.id)}&limit=1000`, [eq.id]);
  const docs = useApi<DocSummary[]>(`/documents?node_id=${enc(eq.id)}`, [eq.id]);
  const plantNow = clock?.now ?? null;
  const range = custom
    ? custom
    : plantNow
      ? { start: hours === "all" ? (clock?.sim_start ?? plantNow) : hoursBack(plantNow, hours), end: plantNow }
      : null;
  const windowAlerts = (plotAlerts.data?.alerts ?? []).filter((a) =>
    range ? alertOverlaps(a.time, a.cleared_at, Date.parse(range.start), Date.parse(range.end)) : false);
  const onTag = windowAlerts.filter((a) => !tag || a.tags.length === 0 || a.tags.some((t) => t.id === tag));
  const markers = (showAlerts ? onTag : []).map((a) => ({
    time: a.time,
    label: a.message,
    kind: a.kind,
    severity: a.severity,
    clearedAt: a.cleared_at,
  }));
  const applyRange = () => {
    const start = fromUtcInput(draftStart);
    const end = fromUtcInput(draftEnd);
    if (!start || !end) {
      setRangeError("Enter both a start and an end.");
      return;
    }
    if (Date.parse(start) >= Date.parse(end)) {
      setRangeError("Start has to be before end.");
      return;
    }
    setRangeError(null);
    setCustom({ start, end });
    setHours(72);
  };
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
          <div className="row small trend-controls">
            <span>Window</span>
            {PRESETS.map((p) => (
              <button key={p.hours} type="button" className={!custom && hours === p.hours ? "primary tiny" : "tiny"}
                      onClick={() => { setCustom(null); setDraftStart(""); setDraftEnd(""); setRangeError(null); setHours(p.hours); }}>
                {p.label}
              </button>
            ))}
            <button type="button" className={!custom && hours === "all" ? "primary tiny" : "tiny"}
                    onClick={() => { setCustom(null); setDraftStart(""); setDraftEnd(""); setRangeError(null); setHours("all"); }}>
              All
            </button>
            <label>From
              <input type="datetime-local" value={draftStart} onChange={(e) => setDraftStart(e.target.value)} aria-label="Window start, UTC" />
            </label>
            <label>To
              <input type="datetime-local" value={draftEnd} onChange={(e) => setDraftEnd(e.target.value)} aria-label="Window end, UTC" />
            </label>
            <button type="button" className="tiny" onClick={applyRange}>Apply</button>
            <label className="trend-alerts">
              <input type="checkbox" checked={showAlerts} onChange={(e) => setShowAlerts(e.target.checked)} />
              Alerts{range ? ` (${onTag.length})` : ""}
            </label>
          </div>
          <div className="muted small">Times are UTC and stop at the plant clock.{range ? ` ${fmtTime(range.start)} – ${fmtTime(range.end)}` : ""}{range && spanHours(range.start, range.end) > 24 * 30 ? " · coarser samples on a long window" : ""}</div>
          {rangeError && <div className="error small">{rangeError}</div>}
          {range && (
            <Trend tagId={tag} start={range.start} end={range.end} markers={markers} height={180} />
          )}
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
