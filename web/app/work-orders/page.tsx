"use client";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo } from "react";
import { useApi, useSession } from "@/lib/session";
import { buildHierarchy, orderTouchesScope, pathOf } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { Alert, CaseSummary, PlantView, WorkOrder } from "@/lib/types";
import { WorkOrderDetail } from "@/components/WorkOrderDetail";
import { ModeNav } from "@/components/ModeNav";
import { WORK_LINKS } from "@/lib/modes";
import { WorkOrderRow } from "@/components/WorkOrderRow";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, Loading } from "@/components/ui";

const PRI_RANK: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3, info: 4 };
const OPEN = new Set(["approved", "in_progress"]);

type StatusFilter = "open" | "closed" | "all";
type SortKey = "priority" | "newest" | "oldest" | "plant";

function isOpen(w: WorkOrder): boolean {
  return OPEN.has(w.status);
}

function WorkOrders() {
  const params = useSearchParams();
  const router = useRouter();
  const { clock } = useSession();
  const { scope } = useHierarchyPin();
  const plant = params.get("plant") ?? "";
  const status = (params.get("status") as StatusFilter | null) ?? "all";
  const sort = (params.get("sort") as SortKey | null) ?? "priority";
  const priority = params.get("priority") ?? "";
  const selectedId = params.get("id");

  const orders = useApi<{ work_orders: WorkOrder[]; plant_time?: string }>("/work-orders");
  const plantView = useApi<PlantView>("/plant");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const alerts = useApi<{ alerts: Alert[] }>("/alerts?limit=300");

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
    router.replace(`/work-orders?${p}`);
  };
  const select = (id: string) => set("id", id);

  const raw = orders.data?.work_orders ?? [];
  const plants = Array.from(new Set(raw.map((w) => w.plant).filter(Boolean))) as string[];
  const priorities = Array.from(new Set(raw.map((w) => w.priority).filter(Boolean)));

  const filtered = raw.filter((w) => {
    if (plant && w.plant !== plant) return false;
    if (priority && w.priority !== priority) return false;
    if (status === "open" && !isOpen(w)) return false;
    if (status === "closed" && isOpen(w)) return false;
    if (scope && !orderTouchesScope(w, scope)) return false;
    return true;
  });

  const list = [...filtered].sort((a, b) => {
    const at = Date.parse(a.time ?? "") || 0;
    const bt = Date.parse(b.time ?? "") || 0;
    if (sort === "newest") return bt - at;
    if (sort === "oldest") return at - bt;
    if (sort === "plant") {
      const pc = (a.plant ?? "").localeCompare(b.plant ?? "");
      if (pc) return pc;
      return (PRI_RANK[a.priority] ?? 9) - (PRI_RANK[b.priority] ?? 9);
    }
    const pa = PRI_RANK[a.priority] ?? 9;
    const pb = PRI_RANK[b.priority] ?? 9;
    if (pa !== pb) return pa - pb;
    if (isOpen(a) !== isOpen(b)) return isOpen(a) ? -1 : 1;
    return bt - at;
  });

  const listKey = list.map((w) => w.id).join("|");
  useEffect(() => {
    if (!listKey) return;
    const ids = listKey.split("|");
    if (selectedId && ids.includes(selectedId)) return;
    const next = new URLSearchParams(params.toString());
    next.set("id", ids[0]);
    router.replace(`/work-orders?${next}`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [listKey, selectedId]);

  const selected = (selectedId && list.find((w) => w.id === selectedId)) || list[0] || null;

  const summary = useMemo(() => {
    const open = raw.filter(isOpen);
    const byPri: Record<string, number> = {};
    for (const w of open) byPri[w.priority] = (byPri[w.priority] ?? 0) + 1;
    return {
      open: open.length,
      closed: raw.length - open.length,
      byPri,
      withCase: open.filter((w) => w.case_id).length,
    };
  }, [raw]);

  const relatedAlerts = (w: WorkOrder): Alert[] => {
    const all = alerts.data?.alerts ?? [];
    const hit = new Map<string, Alert>();
    const targetIds = new Set(w.targets.map((t) => t.id));
    // Expand tag targets to their equipment so alerts on that eq match.
    for (const t of w.targets) {
      const n = pathOf(roots, t.id);
      const eq = [...n].reverse().find((x) => x.level === "equipment");
      if (eq) targetIds.add(eq.id);
    }
    for (const a of all) {
      if (w.case_id && a.case_id === w.case_id) hit.set(a.id, a);
      else if (a.equipment && targetIds.has(a.equipment.id)) hit.set(a.id, a);
      else if (a.tags.some((t) => targetIds.has(t.id))) hit.set(a.id, a);
    }
    return [...hit.values()].sort((x, y) => Date.parse(y.time) - Date.parse(x.time));
  };

  const plantTime = orders.data?.plant_time ?? clock?.now ?? null;
  const loading = !orders.data;
  const quietOpen = !loading && summary.open === 0 && status !== "closed";

  return (
    <div className="wo-page">
      <ModeNav links={WORK_LINKS} label="Work" />
      <header className="wo-header">
        <h1>Work orders</h1>
      <PinnedFilterBanner />
        <p className="lede muted">Select a work order to see its assets, trend, history and related alerts.</p>
      </header>

      <section className="wo-pulse" aria-label="Work order summary">
        {loading ? (
          <span className="muted small">Loading…</span>
        ) : (
          <>
            <span className={`pulse-stat${summary.open ? " hot" : " ok"}`}>
              <strong>{summary.open}</strong> open
            </span>
            <span className="pulse-stat">
              <strong>{summary.closed}</strong> closed
            </span>
            {(["critical", "high", "medium", "low"] as const).map((pri) =>
              summary.byPri[pri] ? (
                <span key={pri} className={`pulse-stat sev-${pri}`}>
                  <strong>{summary.byPri[pri]}</strong> {pri}
                </span>
              ) : null,
            )}
            <span className="pulse-stat muted">
              <strong>{summary.withCase}</strong> with case
            </span>
          </>
        )}
      </section>

      <div className="filters wo-filters">
        <div className="filter-group" role="group" aria-label="Status">
          {(
            [
              ["open", "Open"],
              ["closed", "Closed"],
              ["all", "All"],
            ] as const
          ).map(([v, label]) => (
            <button
              key={v}
              type="button"
              className={`chip${status === v ? " on" : ""}`}
              onClick={() => set("status", v === "all" ? null : v)}
            >
              {label}
            </button>
          ))}
        </div>
        <label className="small filter-sort">
          Priority
          <select
            value={priority}
            onChange={(e) => set("priority", e.target.value || null)}
            aria-label="Priority"
          >
            <option value="">All priorities</option>
            {priorities.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
            {priority && !priorities.includes(priority) && <option value={priority}>{priority}</option>}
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
          <select value={sort} onChange={(e) => set("sort", e.target.value === "priority" ? null : e.target.value)}>
            <option value="priority">Priority</option>
            <option value="newest">Newest</option>
            <option value="oldest">Oldest</option>
            <option value="plant">Plant</option>
          </select>
        </label>
        <span className="muted small">{list.length} shown</span>
      </div>

      {loading ? (
        <Loading error={orders.error} />
      ) : list.length === 0 ? (
        <Empty>
          {quietOpen ? (
            <>
              <strong>All clear.</strong> No open work orders at this plant time
              {priority || plant ? " for the current filters" : ""}. Closed history stays under Closed / All.
            </>
          ) : (
            <>No work orders match these filters at this plant time.</>
          )}
        </Empty>
      ) : (
        <div className="wo-split">
          <div className="wo-list" role="listbox" aria-label="Work orders">
            {list.map((w) => (
              <WorkOrderRow
                key={w.id}
                w={w}
                selected={w.id === selected?.id}
                onSelect={() => select(w.id)}
                plantTime={plantTime}
              />
            ))}
          </div>
          {selected ? (
            <WorkOrderDetail
              w={selected}
              roots={roots}
              tagLabels={tagLabels}
              relatedAlerts={relatedAlerts(selected)}
              caseSummary={selected.case_id ? (cases.data?.cases.find((c) => c.id === selected.case_id) ?? null) : null}
            />
          ) : (
            <div className="wo-detail empty-detail muted">Select a work order to inspect it.</div>
          )}
        </div>
      )}
    </div>
  );
}

export default function WorkOrdersPage() {
  return (
    <Suspense>
      <WorkOrders />
    </Suspense>
  );
}
