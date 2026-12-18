"use client";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo } from "react";
import { useApi, useSession } from "@/lib/session";
import { KINDS, type AlertKind } from "@/lib/format";
import { alertTouchesScope, buildHierarchy, pathOf } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { Alert, CaseSummary, PlantView, WorkOrder } from "@/lib/types";
import { AlertDetail } from "@/components/AlertDetail";
import { ModeNav } from "@/components/ModeNav";
import { WORK_LINKS } from "@/lib/modes";
import { AlertRow, type AlertPathStep } from "@/components/AlertRow";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, Loading } from "@/components/ui";

const ALL: AlertKind[] = ["fault", "control_loop", "upstream", "operator", "data_quality"];
const SEV_RANK: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3, info: 4 };

type StatusFilter = "open" | "cleared" | "all";
type SortKey = "severity" | "newest" | "oldest" | "plant";

function Alerts() {
  const params = useSearchParams();
  const router = useRouter();
  const { clock } = useSession();
  const { scope } = useHierarchyPin();
  // Single kind from the URL (legacy comma lists keep the first value).
  const kindParam = params.get("kind")?.split(",").filter(Boolean)[0] ?? "";
  const kind = (ALL.includes(kindParam as AlertKind) ? kindParam : "") as AlertKind | "";
  const plant = params.get("plant") ?? "";
  const status = (params.get("status") as StatusFilter | null) ?? (params.get("active") === "1" ? "open" : "all");
  const sort = (params.get("sort") as SortKey | null) ?? "severity";
  const selectedId = params.get("id");
  const q = new URLSearchParams({ limit: "300" });
  if (kind) q.set("kind", kind);
  if (plant) q.set("plant", plant);
  const alerts = useApi<{ alerts: Alert[]; plant_time?: string }>(`/alerts?${q}`);
  const plantView = useApi<PlantView>("/plant");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const orders = useApi<{ work_orders: WorkOrder[] }>("/work-orders");

  const roots = useMemo(() => (plantView.data ? buildHierarchy(plantView.data) : []), [plantView.data]);
  const tagLabels = useMemo(() => {
    const out: Record<string, string> = {};
    const walk = (nodes: ReturnType<typeof buildHierarchy>) => {
      for (const n of nodes) {
        if (n.tag) out[n.id] = n.tag.tag || n.label;
        walk(n.children);
      }
    };
    walk(roots);
    return out;
  }, [roots]);

  const set = (k: string, v: string | null) => {
    const p = new URLSearchParams(params.toString());
    if (v) p.set(k, v);
    else p.delete(k);
    if (k === "status") p.delete("active");
    router.replace(`/alerts?${p}`);
  };
  const select = (id: string) => set("id", id);

  const raw = alerts.data?.alerts ?? [];
  const plants = Array.from(new Set(raw.map((a) => a.plant).filter(Boolean))) as string[];
  const filtered = raw.filter((a) => {
    if (status === "open" && !a.active) return false;
    if (status === "cleared" && a.active) return false;
    if (scope && !alertTouchesScope(a, scope)) return false;
    return true;
  });
  const list = [...filtered].sort((a, b) => {
    if (sort === "newest") return Date.parse(b.time) - Date.parse(a.time);
    if (sort === "oldest") return Date.parse(a.time) - Date.parse(b.time);
    if (sort === "plant") {
      const pc = (a.plant ?? "").localeCompare(b.plant ?? "");
      if (pc) return pc;
      return (SEV_RANK[a.severity] ?? 9) - (SEV_RANK[b.severity] ?? 9);
    }
    const sa = SEV_RANK[a.severity] ?? 9;
    const sb = SEV_RANK[b.severity] ?? 9;
    if (sa !== sb) return sa - sb;
    if (a.active !== b.active) return a.active ? -1 : 1;
    return Date.parse(b.time) - Date.parse(a.time);
  });

  const listKey = list.map((a) => a.id).join("|");
  // Keep a selection: URL id if still in the list, else first row.
  useEffect(() => {
    if (!listKey) return;
    const ids = listKey.split("|");
    if (selectedId && ids.includes(selectedId)) return;
    const next = new URLSearchParams(params.toString());
    next.set("id", ids[0]);
    router.replace(`/alerts?${next}`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [listKey, selectedId]);

  const selected = (selectedId && list.find((a) => a.id === selectedId)) || list[0] || null;

  const summary = useMemo(() => {
    const active = raw.filter((a) => a.active);
    const bySev: Record<string, number> = {};
    const byKind: Record<string, number> = {};
    for (const a of active) {
      bySev[a.severity] = (bySev[a.severity] ?? 0) + 1;
      byKind[a.kind] = (byKind[a.kind] ?? 0) + 1;
    }
    return {
      open: active.length,
      cleared: raw.length - active.length,
      bySev,
      byKind,
      withCase: active.filter((a) => a.case_id).length,
    };
  }, [raw]);

  const relatedOrders = (a: Alert): WorkOrder[] => {
    const all = orders.data?.work_orders ?? [];
    const hit = new Map<string, WorkOrder>();
    for (const w of all) {
      if (a.case_id && w.case_id === a.case_id) hit.set(w.id, w);
      else if (
        a.equipment &&
        w.targets.some((t) => t.id === a.equipment!.id) &&
        ["approved", "in_progress", "closed"].includes(w.status)
      ) {
        hit.set(w.id, w);
      }
    }
    return [...hit.values()];
  };

  const pathFor = (a: Alert): AlertPathStep[] => {
    if (!a.equipment) return [];
    return pathOf(roots, a.equipment.id).map((n) => ({
      id: n.id,
      label: n.code && n.level === "plant" ? n.code : n.label,
    }));
  };

  const plantTime = alerts.data?.plant_time ?? clock?.now ?? null;
  const loading = !alerts.data;
  const quietOpen = !loading && summary.open === 0 && status !== "cleared";

  return (
    <div className="alerts-page">
      <ModeNav links={WORK_LINKS} label="Work" />
      <header className="alerts-header">
        <h1>Alerts</h1>
      <PinnedFilterBanner />
        <p className="lede muted">Select an alert to see its trend, asset path, history and related work.</p>
      </header>

      <section className="alerts-pulse" aria-label="Alert summary">
        {loading ? (
          <span className="muted small">Loading…</span>
        ) : (
          <>
            <span className={`pulse-stat${summary.open ? " hot" : " ok"}`}>
              <strong>{summary.open}</strong> open
            </span>
            <span className="pulse-stat">
              <strong>{summary.cleared}</strong> cleared
            </span>
            {(["critical", "high", "medium", "low"] as const).map((sev) =>
              summary.bySev[sev] ? (
                <span key={sev} className={`pulse-stat sev-${sev}`}>
                  <strong>{summary.bySev[sev]}</strong> {sev}
                </span>
              ) : null,
            )}
            {ALL.map((k) =>
              summary.byKind[k] ? (
                <span key={k} className="pulse-stat">
                  {KINDS[k].label} <strong>{summary.byKind[k]}</strong>
                </span>
              ) : null,
            )}
            <span className="pulse-stat muted">
              <strong>{summary.withCase}</strong> with case
            </span>
          </>
        )}
      </section>

      <div className="filters alerts-filters">
        <label className="small filter-sort">
          Status
          <select
            value={status === "open" || status === "cleared" ? status : "all"}
            onChange={(e) => set("status", e.target.value === "all" ? null : e.target.value)}
            aria-label="Status"
          >
            <option value="open">Open</option>
            <option value="cleared">Cleared</option>
            <option value="all">All</option>
          </select>
        </label>
        <label className="small filter-sort">
          Kind
          <select
            value={kind}
            onChange={(e) => set("kind", e.target.value || null)}
            aria-label="Kind"
            title={kind ? KINDS[kind].help : "All alert kinds"}
          >
            <option value="">All kinds</option>
            {ALL.map((k) => (
              <option key={k} value={k} title={KINDS[k].help}>
                {KINDS[k].label}
              </option>
            ))}
          </select>
        </label>
        <select value={plant} onChange={(e) => set("plant", e.target.value || null)} aria-label="Plant">
          <option value="">All plants</option>
          {plants.map((p) => (
            <option key={p}>{p}</option>
          ))}
          {plant && !plants.includes(plant) && <option>{plant}</option>}
        </select>
        <label className="small filter-sort">
          Sort
          <select value={sort} onChange={(e) => set("sort", e.target.value === "severity" ? null : e.target.value)}>
            <option value="severity">Severity</option>
            <option value="newest">Newest</option>
            <option value="oldest">Oldest</option>
            <option value="plant">Plant</option>
          </select>
        </label>
        <span className="muted small">{list.length} shown</span>
      </div>

      {loading ? (
        <Loading error={alerts.error} />
      ) : list.length === 0 ? (
        <Empty>
          {quietOpen ? (
            <>
              <strong>All clear.</strong> No open alerts at this plant time
              {kind || plant ? " for the current filters" : ""}. Cleared history stays under Status → Cleared or All.
            </>
          ) : (
            <>No alerts match these filters at this plant time.</>
          )}
        </Empty>
      ) : (
        <div className="alerts-split">
          <div className="alerts-list" role="listbox" aria-label="Alerts">
            {list.map((a) => (
              <AlertRow
                key={a.id}
                a={a}
                selected={a.id === selected?.id}
                onSelect={() => select(a.id)}
                plantTime={plantTime}
              />
            ))}
          </div>
          {selected ? (
            <AlertDetail
              key={selected.id}
              a={selected}
              path={pathFor(selected)}
              tagLabels={tagLabels}
              workOrders={relatedOrders(selected)}
              caseSummary={selected.case_id ? (cases.data?.cases.find((c) => c.id === selected.case_id) ?? null) : null}
              roots={roots}
              plantTime={plantTime}
            />
          ) : (
            <div className="alert-detail empty-detail muted">Select an alert to inspect it.</div>
          )}
        </div>
      )}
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
