"use client";
import Link from "next/link";
import { useMemo } from "react";
import { useApi } from "@/lib/session";
import { enc, fmtTime } from "@/lib/format";
import { orderTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { WorkOrder } from "@/lib/types";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, Loading, NodeLink, StatusBadge } from "@/components/ui";

export default function WorkOrdersPage() {
  const { scope } = useHierarchyPin();
  const { data, error } = useApi<{ work_orders: WorkOrder[] }>("/work-orders");
  const orders = useMemo(() => {
    const rows = data?.work_orders ?? [];
    if (!scope) return rows;
    return rows.filter((w) => orderTouchesScope(w, scope));
  }, [data, scope]);
  if (!data) return <Loading error={error} />;
  return (
    <div>
      <h1>Work orders</h1>
      <PinnedFilterBanner />
      {orders.length === 0 ? <Empty>No work orders at this plant time.</Empty> : (
        <table className="list">
          <thead><tr><th>Work order</th><th>Targets</th><th>Created</th><th>Status</th><th>Priority</th><th>Cost</th><th>Finding</th></tr></thead>
          <tbody>
            {orders.map((w) => (
              <tr key={w.id}>
                <td>{w.title}<div className="muted small">{w.id}{w.case_id && <> · <NodeLink id={w.case_id} label={w.case_id} /></>}</div></td>
                <td className="small">
                  {w.targets.map((t) => (
                    <div key={t.id}>
                      <NodeLink id={t.id} label={t.label} />
                      <Link href={`/plant?asset=${enc(t.id)}`}>Plot tags</Link>
                    </div>
                  ))}
                </td>
                <td className="small">{fmtTime(w.time)}</td>
                <td><StatusBadge status={w.status} />{w.closed_at && <div className="muted small">{fmtTime(w.closed_at)}</div>}</td>
                <td>{w.priority}</td>
                <td>{w.cost != null ? w.cost.toLocaleString() : "–"}</td>
                <td className="small">{w.finding ?? "–"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
