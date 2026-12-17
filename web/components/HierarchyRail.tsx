"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useMemo } from "react";
import { AssetTree } from "@/components/AssetTree";
import { findNode, workBadges } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { useApi } from "@/lib/session";
import type { CaseSummary, WorkOrder } from "@/lib/types";

/** Shell left rail: selecting a node sets the global hierarchy filter. */
export function HierarchyRail() {
  const pathname = usePathname();
  const router = useRouter();
  const params = useSearchParams();
  const { pin, roots, setPin } = useHierarchyPin();
  const cases = useApi<{ cases: CaseSummary[] }>("/cases");
  const orders = useApi<{ work_orders: WorkOrder[] }>("/work-orders");
  const counts = useMemo(
    () => workBadges(roots, cases.data?.cases ?? [], orders.data?.work_orders ?? []),
    [roots, cases.data, orders.data],
  );

  const onSelect = (id: string) => {
    const node = findNode(roots, id);
    if (!node) return;
    setPin({ id: node.id, label: node.label });

    // Keep Plant / Explorer / Graph URL in sync so detail panes follow the rail.
    if (pathname === "/plant") {
      const next = new URLSearchParams(params.toString());
      next.set("asset", id);
      router.replace(`/plant?${next}`);
      return;
    }
    if (pathname === "/graphs" || pathname === "/explorer") {
      const next = new URLSearchParams(params.toString());
      next.set("asset", id);
      router.replace(`/graphs?${next}`);
      return;
    }
    if (pathname === "/graph") {
      router.replace(`/graph?node=${encodeURIComponent(id)}`);
    }
  };

  if (roots.length === 0) {
    return (
      <aside className="home-tree shell-rail" aria-label="Asset hierarchy">
        <div className="hier">
          <div className="hier-head">
            <span className="hier-title">Hierarchy</span>
          </div>
          <div className="muted small pad">Loading plant…</div>
        </div>
      </aside>
    );
  }

  return (
    <aside className="home-tree shell-rail" aria-label="Asset hierarchy">
      <AssetTree
        roots={roots}
        selectedId={pin?.id ?? null}
        pinnedId={pin?.id ?? null}
        onSelect={onSelect}
        counts={counts}
      />
    </aside>
  );
}
