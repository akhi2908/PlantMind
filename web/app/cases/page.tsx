"use client";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo } from "react";
import { useApi, useSession } from "@/lib/session";
import { buildHierarchy, caseTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { CaseSummary, PlantView, WorkOrder } from "@/lib/types";
import { CaseDetail } from "@/components/CaseDetail";
import { ModeNav } from "@/components/ModeNav";
import { WORK_LINKS } from "@/lib/modes";
import { CaseRow } from "@/components/CaseRow";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, Loading } from "@/components/ui";

const OPEN = new Set(["open", "investigating"]);

type StatusFilter = "open" | "closed" | "all";
type SortKey = "newest" | "oldest" | "plant" | "life";

function isOpen(c: CaseSummary): boolean {
  return OPEN.has(c.status);
}

function Cases() {
  const params = useSearchParams();
  const router = useRouter();
  const { clock } = useSession();
  const { scope } = useHierarchyPin();
  const plant = params.get("plant") ?? "";
  const status = (params.get("status") as StatusFilter | null) ?? "all";
  const sort = (params.get("sort") as SortKey | null) ?? "newest";
  const selectedId = params.get("id");

  const cases = useApi<{ cases: CaseSummary[]; plant_time?: string }>("/cases");
  const plantView = useApi<PlantView>("/plant");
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
    router.replace(`/cases?${p}`);
  };
  const select = (id: string) => set("id", id);

  const raw = cases.data?.cases ?? [];
  const plants = Array.from(new Set(raw.map((c) => c.plant).filter(Boolean))) as string[];

  const filtered = raw.filter((c) => {
    if (plant && c.plant !== plant) return false;
    if (status === "open" && !isOpen(c)) return false;
    if (status === "closed" && isOpen(c)) return false;
    if (scope && !caseTouchesScope(c, scope)) return false;
    return true;
  });

  const list = [...filtered].sort((a, b) => {
    const at = Date.parse(a.opened_at ?? "") || 0;
    const bt = Date.parse(b.opened_at ?? "") || 0;
    if (sort === "oldest") return at - bt;
    if (sort === "plant") {
      const pc = (a.plant ?? "").localeCompare(b.plant ?? "");
      if (pc) return pc;
      return bt - at;
    }
    if (sort === "life") {
      const al = a.remaining_life?.hours_left;
      const bl = b.remaining_life?.hours_left;
      if (al == null && bl == null) return bt - at;
      if (al == null) return 1;
      if (bl == null) return -1;
      return al - bl;
    }
    if (isOpen(a) !== isOpen(b)) return isOpen(a) ? -1 : 1;
    return bt - at;
  });

  const listKey = list.map((c) => c.id).join("|");
  useEffect(() => {
    if (!listKey) return;
    const ids = listKey.split("|");
    if (selectedId && ids.includes(selectedId)) return;
    const next = new URLSearchParams(params.toString());
    next.set("id", ids[0]);
    router.replace(`/cases?${next}`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [listKey, selectedId]);

  const selected = (selectedId && list.find((c) => c.id === selectedId)) || list[0] || null;

  const summary = useMemo(() => {
    const open = raw.filter(isOpen);
    const withLife = open.filter((c) => c.remaining_life?.hours_left != null).length;
    const urgent = open.filter((c) => (c.remaining_life?.hours_left ?? Infinity) <= 24).length;
    return {
      open: open.length,
      closed: raw.length - open.length,
      withLife,
      urgent,
    };
  }, [raw]);

  const relatedOrders = (c: CaseSummary): WorkOrder[] =>
    (orders.data?.work_orders ?? []).filter((w) => w.case_id === c.id);

  const plantTime = cases.data?.plant_time ?? clock?.now ?? null;
  const loading = !cases.data;
  const quietOpen = !loading && summary.open === 0 && status !== "closed";

  return (
    <div className="cases-page">
      <ModeNav links={WORK_LINKS} label="Work" />
      <header className="cases-header">
        <h1>Cases</h1>
      <PinnedFilterBanner />
        <p className="lede muted">
          Select a case to see its assets, failure modes, trend, history and related alerts.
        </p>
      </header>

      <section className="cases-pulse" aria-label="Case summary">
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
            {summary.urgent > 0 && (
              <span className="pulse-stat sev-high">
                <strong>{summary.urgent}</strong> ≤24 h life
              </span>
            )}
            <span className="pulse-stat muted">
              <strong>{summary.withLife}</strong> with life estimate
            </span>
          </>
        )}
      </section>

      <div className="filters cases-filters">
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
        <select value={plant} onChange={(e) => set("plant", e.target.value || null)} aria-label="Plant">
          <option value="">All plants</option>
          {plants.map((p) => (
            <option key={p}>{p}</option>
          ))}
          {plant && !plants.includes(plant) && <option>{plant}</option>}
        </select>
        <label className="small filter-sort">
          Sort
          <select value={sort} onChange={(e) => set("sort", e.target.value === "newest" ? null : e.target.value)}>
            <option value="newest">Newest</option>
            <option value="oldest">Oldest</option>
            <option value="life">Remaining life</option>
            <option value="plant">Plant</option>
          </select>
        </label>
        <span className="muted small">{list.length} shown</span>
      </div>

      {loading ? (
        <Loading error={cases.error} />
      ) : list.length === 0 ? (
        <Empty>
          {quietOpen ? (
            <>
              <strong>All clear.</strong> No open cases at this plant time
              {plant ? " for the current filters" : ""}. Closed history stays under Closed / All. Try “Next case” in
              the clock bar when available.
            </>
          ) : (
            <>No cases match these filters at this plant time.</>
          )}
        </Empty>
      ) : (
        <div className="cases-split">
          <div className="cases-list" role="listbox" aria-label="Cases">
            {list.map((c) => (
              <CaseRow
                key={c.id}
                c={c}
                selected={c.id === selected?.id}
                onSelect={() => select(c.id)}
                plantTime={plantTime}
              />
            ))}
          </div>
          {selected ? (
            <CaseDetail
              summary={selected}
              roots={roots}
              tagLabels={tagLabels}
              relatedOrders={relatedOrders(selected)}
            />
          ) : (
            <div className="case-detail empty-detail muted">Select a case to inspect it.</div>
          )}
        </div>
      )}
    </div>
  );
}

export default function CasesPage() {
  return (
    <Suspense>
      <Cases />
    </Suspense>
  );
}
