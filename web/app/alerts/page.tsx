"use client";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useMemo } from "react";
import { useApi } from "@/lib/session";
import { KINDS, type AlertKind } from "@/lib/format";
import { alertTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { Alert } from "@/lib/types";
import { AlertRow } from "@/components/AlertRow";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, KindBadge, Loading } from "@/components/ui";

const ALL: AlertKind[] = ["fault", "control_loop", "upstream", "operator", "data_quality"];

function Alerts() {
  const params = useSearchParams();
  const router = useRouter();
  const { scope } = useHierarchyPin();
  const kinds = (params.get("kind")?.split(",").filter(Boolean) ?? []) as AlertKind[];
  const plant = params.get("plant") ?? "";
  const active = params.get("active") === "1";
  const q = new URLSearchParams({ limit: "300" });
  if (kinds.length) q.set("kind", kinds.join(","));
  if (plant) q.set("plant", plant);
  const { data, error } = useApi<{ alerts: Alert[] }>(`/alerts?${q}`);
  const set = (k: string, v: string | null) => {
    const p = new URLSearchParams(params.toString());
    if (v) p.set(k, v);
    else p.delete(k);
    router.replace(`/alerts?${p}`);
  };
  const toggle = (k: AlertKind) => {
    const next = kinds.includes(k) ? kinds.filter((x) => x !== k) : [...kinds, k];
    set("kind", next.join(",") || null);
  };
  const list = useMemo(() => {
    let rows = (data?.alerts ?? []).filter((a) => !active || a.active);
    if (scope) rows = rows.filter((a) => alertTouchesScope(a, scope));
    return rows;
  }, [data, active, scope]);
  const plants = Array.from(new Set((data?.alerts ?? []).map((a) => a.plant).filter(Boolean))) as string[];
  return (
    <div>
      <h1>Alerts</h1>
      <PinnedFilterBanner />
      <div className="filters">
        {ALL.map((k) => (
          <button key={k} className={`chip${kinds.includes(k) ? " on" : ""}`} onClick={() => toggle(k)} title={KINDS[k].help}>
            <KindBadge kind={k} />
          </button>
        ))}
        <select value={plant} onChange={(e) => set("plant", e.target.value || null)}>
          <option value="">All plants</option>
          {plants.map((p) => (
            <option key={p}>{p}</option>
          ))}
          {plant && !plants.includes(plant) && <option>{plant}</option>}
        </select>
        <label className="small">
          <input type="checkbox" checked={active} onChange={(e) => set("active", e.target.checked ? "1" : null)} /> active only
        </label>
        <span className="muted small">{list.length} shown</span>
      </div>
      {!data ? <Loading error={error} /> : list.length === 0 ? <Empty>No alerts at this plant time.</Empty> :
        list.map((a) => <AlertRow key={a.id} a={a} />)}
    </div>
  );
}

export default function AlertsPage() {
  return (
    <Suspense>
      <Alerts />
    </Suspense>
  );
}
