"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useMemo } from "react";
import { AssetTree } from "@/components/AssetTree";
import { findNode, workBadges } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { useApi } from "@/lib/session";
import type { CaseSummary, WorkOrder } from "@/lib/types";

function PinGlyph({ filled }: { filled: boolean }) {
  return (
    <svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true">
      {filled ? (
        <path
          fill="currentColor"
          d="M9.2 1.2a.75.75 0 0 1 1.06 0l4.54 4.54a.75.75 0 0 1-.2 1.22l-2.15.86-1.48 3.46a.75.75 0 0 1-1.2.28L7.7 9.49 3.9 13.3a.75.75 0 0 1-1.06-1.06l3.8-3.8-2.07-2.07a.75.75 0 0 1 .28-1.2l3.46-1.48.86-2.15a.75.75 0 0 1 .03-.34Z"
        />
      ) : (
        <path
          fill="none"
          stroke="currentColor"
          strokeWidth="1.3"
          strokeLinejoin="round"
          d="M9.4 1.8 14.2 6.6l-1.9.76-1.35 3.15-2.05-2.05-3.35 3.35-1.05-1.05 3.35-3.35-2.05-2.05 3.15-1.35.75-1.9Z"
        />
      )}
    </svg>
  );
}

/** Dock control for the shell hierarchy panel. Lives on the panel, not in the top bar. */
export function RailPinButton({ docked, onToggle }: { docked: boolean; onToggle: () => void }) {
  return (
    <button
      type="button"
      className={docked ? "rail-pin on" : "rail-pin"}
      aria-pressed={docked}
      aria-label={docked ? "Unpin hierarchy panel" : "Pin hierarchy panel"}
      title={docked ? "Unpin panel" : "Pin panel to keep it docked"}
      onClick={onToggle}
    >
      <PinGlyph filled={docked} />
    </button>
  );
}

/** Shell left rail: selecting a node sets the global hierarchy filter. */
export function HierarchyRail({ docked, onToggleDock }: { docked: boolean; onToggleDock: () => void }) {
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
            <div className="hier-title-row">
              <span className="hier-title">Hierarchy</span>
              <RailPinButton docked={docked} onToggle={onToggleDock} />
            </div>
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
        headerAction={<RailPinButton docked={docked} onToggle={onToggleDock} />}
      />
    </aside>
  );
}
