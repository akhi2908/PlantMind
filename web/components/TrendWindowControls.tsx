"use client";

import { useState } from "react";
import { fmtTime } from "@/lib/format";
import { fromUtcInput, PRESETS, spanHours, toUtcInput } from "@/lib/trendWindow";
import type { GraphsWindow } from "@/lib/graphsUrl";

/** Shared preset / All / custom UTC range controls used by Explorer and the equipment trend. */
export function TrendWindowControls({
  win,
  range,
  showAlerts,
  alertCount,
  onPreset,
  onAll,
  onCustom,
  onToggleAlerts,
}: {
  win: GraphsWindow;
  range: { start: string; end: string } | null;
  showAlerts: boolean;
  alertCount?: number;
  onPreset: (hours: number) => void;
  onAll: () => void;
  onCustom: (start: string, end: string) => void;
  onToggleAlerts?: (on: boolean) => void;
}) {
  const [draftStart, setDraftStart] = useState(() => (win.kind === "custom" ? toUtcInput(win.start) : ""));
  const [draftEnd, setDraftEnd] = useState(() => (win.kind === "custom" ? toUtcInput(win.end) : ""));
  const [rangeError, setRangeError] = useState<string | null>(null);

  const applyRange = () => {
    const start = fromUtcInput(draftStart);
    const end = fromUtcInput(draftEnd);
    if (!start || !end) {
      setRangeError("Enter both a start and an end.");
      return;
    }
    if (Date.parse(start) >= Date.parse(end)) {
      setRangeError("Start has to be before end.");
      return;
    }
    setRangeError(null);
    onCustom(start, end);
  };

  const clearCustomDraft = () => {
    setDraftStart("");
    setDraftEnd("");
    setRangeError(null);
  };

  return (
    <div className="trend-window">
      <div className="row small trend-controls">
        <span className="trend-window-label">Window</span>
        {PRESETS.map((p) => (
          <button
            key={p.hours}
            type="button"
            className={win.kind === "preset" && win.hours === p.hours ? "primary tiny" : "tiny"}
            onClick={() => {
              clearCustomDraft();
              onPreset(p.hours);
            }}
          >
            {p.label}
          </button>
        ))}
        <button
          type="button"
          className={win.kind === "all" ? "primary tiny" : "tiny"}
          onClick={() => {
            clearCustomDraft();
            onAll();
          }}
        >
          All
        </button>
        <label>
          From
          <input
            type="datetime-local"
            value={draftStart}
            onChange={(e) => setDraftStart(e.target.value)}
            aria-label="Window start, UTC"
          />
        </label>
        <label>
          To
          <input
            type="datetime-local"
            value={draftEnd}
            onChange={(e) => setDraftEnd(e.target.value)}
            aria-label="Window end, UTC"
          />
        </label>
        <button type="button" className="tiny" onClick={applyRange}>
          Apply
        </button>
        {onToggleAlerts && (
          <label className="trend-alerts">
            <input type="checkbox" checked={showAlerts} onChange={(e) => onToggleAlerts(e.target.checked)} />
            Alerts{range && alertCount != null ? ` (${alertCount})` : ""}
          </label>
        )}
      </div>
      <div className="muted small">
        Times are UTC and stop at the plant clock.
        {range ? ` ${fmtTime(range.start)} – ${fmtTime(range.end)}` : ""}
        {range && spanHours(range.start, range.end) > 24 * 30 ? " · coarser samples on a long window" : ""}
      </div>
      {rangeError && <div className="error small">{rangeError}</div>}
    </div>
  );
}
