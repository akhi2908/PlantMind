"use client";

import { useHierarchyPin } from "@/lib/hierarchyPin";

/** Compact banner when a hierarchy scope is active (lists + detail pages). */
export function PinnedFilterBanner() {
  const { pin, unpin } = useHierarchyPin();
  if (!pin) return null;
  return (
    <div className="pin-banner" role="status">
      <span>
        Scoped to <strong>{pin.label}</strong> and below
      </span>
      <button type="button" className="link" onClick={unpin}>
        Clear
      </button>
    </div>
  );
}
