"use client";
// The plant as it is at the session clock: KPIs, then units and equipment coloured by their worst active alert.
import Link from "next/link";
import { useMemo, useState } from "react";
import { useApi } from "@/lib/session";
import { KINDS, enc, fmtNum, type AlertKind } from "@/lib/format";
import type { Alert, Equipment, Kpi, PlantView } from "@/lib/types";
import { KindBadge, Loading } from "@/components/ui";
import { EquipmentPanel } from "@/components/EquipmentPanel";
import { TrendChart } from "@/components/TrendChart";

function Kpis() {
  const { data } = useApi<{ kpis: Kpi[] }>("/kpis?hours=72");
  if (!data) return null;
  return (
    <section className="kpis">
      {data.kpis.map((k) => {
        const off = k.target != null && k.value != null &&
          (k.better === "higher" ? k.value < k.target * 0.97 : k.value > k.target * 1.03);
        return (
          <div key={k.id} className={`kpi card${off ? " off" : ""}`} title={k.description ?? ""}>
            <div className="kpi-name">
              <span className="badge plant">{k.plant}</span> {k.name}
            </div>
            <div className="kpi-value">
              {fmtNum(k.value)} <span className="muted small">{k.units}</span>
            </div>
            <div className="muted small">
              {k.target != null ? `target ${fmtNum(k.target)} · ` : ""}
              {k.better} is better
            </div>
            <TrendChart points={k.series} height={40} target={k.target} bare />
          </div>
        );
      })}
    </section>
  );
}

function Legend() {
  return (
    <div className="legend small">
      {(["ok", "fault", "control_loop", "upstream", "operator", "data_quality"] as const).map((k) => (
        <span key={k} title={KINDS[k].help}>
          <KindBadge kind={k} />
        </span>
      ))}
    </div>
  );
}

export default function PlantPage() {
  const { data, error } = useApi<PlantView>("/plant");
  const alerts = useApi<{ alerts: Alert[] }>("/alerts?hours=24&limit=8&kind=fault,upstream,control_loop");
  const [sel, setSel] = useState<string | null>(null);
  const selected = useMemo<Equipment | null>(() => {
    for (const p of data?.plants ?? []) for (const u of p.units) for (const e of u.equipment) if (e.id === sel) return e;
    return null;
  }, [data, sel]);
  if (!data) return <Loading error={error} />;
  return (
    <div className="plant-page">
      <Kpis />
      <div className="split">
        <div className="plants">
          <Legend />
          {data.plants.map((p) => (
            <section key={p.id} className="plant card">
              <h2>
                {p.label} <span className="badge plant">{p.code}</span>
              </h2>
              <div className="units">
                {p.units.map((u) => (
                  <div key={u.id} className="unit">
                    <h3>{u.label}</h3>
                    <div className="eqs">
                      {u.equipment.map((e) => (
                        <button key={e.id} className={`eq status-${e.status}${sel === e.id ? " sel" : ""}`}
                                onClick={() => setSel(sel === e.id ? null : e.id)}
                                title={e.alerts.map((a) => `${KINDS[a.kind as AlertKind].label}: ${a.message}`).join("\n") || "Normal"}>
                          <span className="eq-id">{e.id.split(":")[2]}</span>
                          <span className="eq-label">{e.label}</span>
                          {e.alerts.length > 0 && <span className="eq-count">{e.alerts.length}</span>}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
        <div className="side">
          {selected ? (
            <EquipmentPanel eq={selected} onClose={() => setSel(null)} />
          ) : (
            <section className="card">
              <h3>Last 24 h: faults, upstream and loop alerts</h3>
              {alerts.data?.alerts.length === 0 && <div className="muted">None in the last 24 hours of plant time.</div>}
              {alerts.data?.alerts.map((a) => (
                <div key={a.id} className="mini-alert">
                  <KindBadge kind={a.kind} /> <span className="small">{a.message}</span>
                </div>
              ))}
              <p className="small">
                <Link href="/alerts">All alerts →</Link> · Select equipment for its tags, trends and documents.
              </p>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
