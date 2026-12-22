"use client";
// Approvals inbox: scan list + selection detail (mirrors Alerts master–detail).
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo } from "react";
import { useApi, useSession } from "@/lib/session";
import { buildHierarchy, findNode, pathOf, proposalTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { localId } from "@/lib/attention";
import {
  PROPOSAL_KINDS,
  kindLabel,
  proposalTarget,
  type ProposalKind,
} from "@/lib/proposalTarget";
import type { Alert, CaseSummary, PlantView, Proposal, WorkOrder } from "@/lib/types";
import { ProposalDetail } from "@/components/ProposalDetail";
import { ModeNav } from "@/components/ModeNav";
import { WORK_LINKS } from "@/lib/modes";
import { ProposalRow } from "@/components/ProposalRow";
import { Empty, Loading } from "@/components/ui";

const STATUSES = ["pending", "approved", "rejected", "expired", "applied"] as const;
type StatusFilter = (typeof STATUSES)[number] | "all";
type SortKey = "newest" | "oldest" | "kind" | "plant";

function Approvals() {
  const params = useSearchParams();
  const router = useRouter();
  const { me, clock, refresh } = useSession();
  const { scope } = useHierarchyPin();
  const statusParam = params.get("status") ?? "pending";
  const status = (STATUSES.includes(statusParam as (typeof STATUSES)[number]) || statusParam === "all"
    ? statusParam
    : "pending") as StatusFilter;
  const kindParam = params.get("kind") ?? "";
  const kind = (PROPOSAL_KINDS.includes(kindParam as ProposalKind) ? kindParam : "") as ProposalKind | "";
  const plant = params.get("plant") ?? "";
  const sort = (params.get("sort") as SortKey | null) ?? "newest";
  const selectedId = params.get("id");

  const proposals = useApi<{ proposals: Proposal[]; plant_time?: string }>("/proposals");
  const plantView = useApi<PlantView>("/plant");
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const orders = useApi<{ work_orders: WorkOrder[] }>("/work-orders");
  const alerts = useApi<{ alerts: Alert[] }>("/alerts?limit=300");

  const roots = useMemo(() => (plantView.data ? buildHierarchy(plantView.data) : []), [plantView.data]);
  const plantsList = plantView.data?.plants ?? [];

  const set = (k: string, v: string | null) => {
    const p = new URLSearchParams(params.toString());
    if (v) p.set(k, v);
    else p.delete(k);
    router.replace(`/approvals?${p}`);
  };
  const select = (id: string) => set("id", id);

  const raw = proposals.data?.proposals ?? [];
  const plantCodes = Array.from(
    new Set(
      raw
        .map((p) => proposalTarget(p, plantsList, cases.data?.cases ?? []).plant)
        .filter(Boolean) as string[],
    ),
  );

  const filtered = raw.filter((p) => {
    if (status !== "all" && p.status !== status) return false;
    if (kind && p.kind !== kind) return false;
    if (plant) {
      const t = proposalTarget(p, plantsList, cases.data?.cases ?? []);
      if (t.plant !== plant && p.plant !== plant) return false;
    }
    if (scope && !proposalTouchesScope(p, scope)) return false;
    return true;
  });

  const list = [...filtered].sort((a, b) => {
    if (sort === "oldest") return Date.parse(a.time ?? "") - Date.parse(b.time ?? "");
    if (sort === "kind") {
      const kc = a.kind.localeCompare(b.kind);
      if (kc) return kc;
      return Date.parse(b.time ?? "") - Date.parse(a.time ?? "");
    }
    if (sort === "plant") {
      const ta = proposalTarget(a, plantsList, cases.data?.cases ?? []).plant ?? "";
      const tb = proposalTarget(b, plantsList, cases.data?.cases ?? []).plant ?? "";
      const pc = ta.localeCompare(tb);
      if (pc) return pc;
      return Date.parse(b.time ?? "") - Date.parse(a.time ?? "");
    }
    // pending first within newest
    if (a.status === "pending" && b.status !== "pending") return -1;
    if (b.status === "pending" && a.status !== "pending") return 1;
    return Date.parse(b.time ?? "") - Date.parse(a.time ?? "");
  });

  const listKey = list.map((p) => p.id).join("|");
  useEffect(() => {
    if (!listKey) return;
    const ids = listKey.split("|");
    if (selectedId && ids.includes(selectedId)) return;
    const next = new URLSearchParams(params.toString());
    next.set("id", ids[0]);
    router.replace(`/approvals?${next}`);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [listKey, selectedId]);

  const selected = (selectedId && list.find((p) => p.id === selectedId)) || list[0] || null;

  const summary = useMemo(() => {
    const byStatus: Record<string, number> = {};
    const byKind: Record<string, number> = {};
    for (const p of raw) {
      byStatus[p.status] = (byStatus[p.status] ?? 0) + 1;
      byKind[p.kind] = (byKind[p.kind] ?? 0) + 1;
    }
    return {
      pending: byStatus.pending ?? 0,
      decided: raw.length - (byStatus.pending ?? 0),
      byStatus,
      byKind,
      withCase: raw.filter((p) => p.case_id).length,
    };
  }, [raw]);

  const targetOf = (p: Proposal) => proposalTarget(p, plantsList, cases.data?.cases ?? []);

  const pathFor = (p: Proposal) => {
    const t = targetOf(p);
    const id = t.equipmentId ?? t.tagId;
    if (!id) return [];
    return pathOf(roots, id).map((n) => ({
      id: n.id,
      label: n.code && n.level === "plant" ? n.code : n.label,
    }));
  };

  const whereFor = (p: Proposal): string | null => {
    const t = targetOf(p);
    if (t.equipmentId) {
      const n = findNode(roots, t.equipmentId);
      return n?.label ?? localId(t.equipmentId);
    }
    if (t.tagId) return t.tagId.replace(/^tag:[^:]+:/, "");
    return null;
  };

  const relatedOrders = (p: Proposal): WorkOrder[] => {
    const all = orders.data?.work_orders ?? [];
    const hit = new Map<string, WorkOrder>();
    const t = targetOf(p);
    for (const w of all) {
      if (p.work_order_id && w.id === p.work_order_id) hit.set(w.id, w);
      else if (p.case_id && w.case_id === p.case_id) hit.set(w.id, w);
      else if (t.equipmentId && w.targets.some((x) => x.id === t.equipmentId)) hit.set(w.id, w);
    }
    return [...hit.values()];
  };

  const relatedAlerts = (p: Proposal): Alert[] => {
    const all = alerts.data?.alerts ?? [];
    const t = targetOf(p);
    return all.filter((a) => {
      if (p.case_id && a.case_id === p.case_id) return true;
      if (t.equipmentId && a.equipment?.id === t.equipmentId) return true;
      return false;
    });
  };

  const plantTime = proposals.data?.plant_time ?? clock?.now ?? null;
  const loading = !proposals.data;
  const quietPending = !loading && summary.pending === 0 && status === "pending";

  return (
    <div className="approvals-page">
      <ModeNav links={WORK_LINKS} label="Work" />
      <header className="alerts-header">
        <h1>Approvals</h1>
      <PinnedFilterBanner />
        <p className="lede muted">
          Select a proposal to see its asset path, change, history and linked case, work order and alerts.
        </p>
      </header>

      <section className="alerts-pulse" aria-label="Approvals summary">
        {loading ? (
          <span className="muted small">Loading…</span>
        ) : (
          <>
            <span className={`pulse-stat${summary.pending ? " hot" : " ok"}`}>
              <strong>{summary.pending}</strong> pending
            </span>
            <span className="pulse-stat">
              <strong>{summary.decided}</strong> decided
            </span>
            {PROPOSAL_KINDS.map((k) =>
              summary.byKind[k] ? (
                <span key={k} className="pulse-stat">
                  {kindLabel(k)} <strong>{summary.byKind[k]}</strong>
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
        <div className="filter-group" role="group" aria-label="Status">
          {(
            [
              ["pending", "Pending"],
              ["approved", "Approved"],
              ["rejected", "Rejected"],
              ["expired", "Expired"],
              ["applied", "Applied"],
              ["all", "All"],
            ] as const
          ).map(([v, label]) => (
            <button
              key={v}
              type="button"
              className={`chip${status === v ? " on" : ""}`}
              onClick={() => set("status", v === "pending" ? null : v)}
            >
              {label}
              {v !== "all" && summary.byStatus[v] != null && (
                <span className="count">{summary.byStatus[v] ?? 0}</span>
              )}
            </button>
          ))}
        </div>
        <label className="small filter-sort">
          Kind
          <select value={kind} onChange={(e) => set("kind", e.target.value || null)} aria-label="Kind">
            <option value="">All kinds</option>
            {PROPOSAL_KINDS.map((k) => (
              <option key={k} value={k}>
                {kindLabel(k)}
              </option>
            ))}
          </select>
        </label>
        <select value={plant} onChange={(e) => set("plant", e.target.value || null)} aria-label="Plant">
          <option value="">All plants</option>
          {plantCodes.map((c) => (
            <option key={c}>{c}</option>
          ))}
          {plant && !plantCodes.includes(plant) && <option>{plant}</option>}
        </select>
        <label className="small filter-sort">
          Sort
          <select value={sort} onChange={(e) => set("sort", e.target.value === "newest" ? null : e.target.value)}>
            <option value="newest">Newest</option>
            <option value="oldest">Oldest</option>
            <option value="kind">Kind</option>
            <option value="plant">Plant</option>
          </select>
        </label>
        <span className="muted small">{list.length} shown</span>
      </div>

      {loading ? (
        <Loading error={proposals.error} />
      ) : list.length === 0 ? (
        <Empty>
          {quietPending ? (
            <>
              <strong>Queue clear.</strong> No pending proposals at this plant time
              {kind || plant ? " for the current filters" : ""}. History stays under the other status chips.
            </>
          ) : (
            <>No proposals match these filters at this plant time.</>
          )}
        </Empty>
      ) : (
        <div className="alerts-split approvals-split">
          <div className="alerts-list" role="listbox" aria-label="Proposals">
            {list.map((p) => (
              <ProposalRow
                key={p.id}
                p={{ ...p, plant: targetOf(p).plant ?? p.plant }}
                selected={p.id === selected?.id}
                onSelect={() => select(p.id)}
                plantTime={plantTime}
                where={whereFor(p)}
              />
            ))}
          </div>
          {selected ? (
            <ProposalDetail
              p={selected}
              path={pathFor(selected)}
              target={targetOf(selected)}
              workOrder={
                selected.work_order_id
                  ? (orders.data?.work_orders.find((w) => w.id === selected.work_order_id) ?? null)
                  : null
              }
              relatedOrders={relatedOrders(selected)}
              relatedAlerts={relatedAlerts(selected)}
              caseSummary={
                selected.case_id ? (cases.data?.cases.find((c) => c.id === selected.case_id) ?? null) : null
              }
              roots={roots}
              canDecide={!!me?.is_approver}
              onDone={refresh}
            />
          ) : (
            <div className="proposal-detail empty-detail muted">Select a proposal to inspect it.</div>
          )}
        </div>
      )}
    </div>
  );
}

export default function ApprovalsPage() {
  return (
    <Suspense>
      <Approvals />
    </Suspense>
  );
}
