"use client";

import { useHierarchyPin } from "@/lib/hierarchyPin";

/** Compact banner on list pages when a hierarchy pin is active. */
export function PinnedFilterBanner() {
  const { pin, unpin } = useHierarchyPin();
  if (!pin) return null;
  return (
    <div className="pin-banner" role="status">
      <span>
        Filtered to <strong>{pin.label}</strong> and below
      </span>
      <button type="button" className="link" onClick={unpin}>
        Unpin
      </button>
    </div>
  );
}

/** Pin / unpin the current hierarchy selection. */
export function PinToggle({
  node,
}: {
  node: { id: string; label: string } | null;
}) {
  const { isPinned, setPin, unpin } = useHierarchyPin();
  if (!node) return null;
  const on = isPinned(node.id);
  return (
    <button
      type="button"
      className={on ? "btn pin-toggle on" : "btn pin-toggle"}
      title={on ? "Unpin this filter" : "Pin this element as a filter on every page"}
      aria-pressed={on}
      onClick={() => (on ? unpin() : setPin(node))}
    >
      {on ? "Unpin" : "Pin filter"}
    </button>
  );
}
