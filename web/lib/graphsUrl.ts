// URL state for the Graphs workbench: which tags to plot and which time window to use.

import { hoursBack, PRESETS } from "./trendWindow";

export const MAX_PLOT_TAGS = 4;

export type GraphsWindow =
  | { kind: "preset"; hours: number }
  | { kind: "all" }
  | { kind: "custom"; start: string; end: string };

function isoOk(value: string | null): value is string {
  return !!value && !Number.isNaN(Date.parse(value));
}

export function parseTagList(raw: string | null): string[] {
  if (!raw) return [];
  const seen = new Set<string>();
  const out: string[] = [];
  for (const part of raw.split(",")) {
    const id = part.trim();
    if (!id || seen.has(id)) continue;
    seen.add(id);
    out.push(id);
    if (out.length >= MAX_PLOT_TAGS) break;
  }
  return out;
}

export function parseWindow(params: URLSearchParams, plantNow: string | null): GraphsWindow {
  const start = params.get("start");
  const end = params.get("end");
  if (isoOk(start) && isoOk(end)) return { kind: "custom", start, end };
  if (params.get("all") === "1" || params.get("hours") === "all") return { kind: "all" };
  const hours = Number(params.get("hours"));
  if (Number.isFinite(hours) && PRESETS.some((p) => p.hours === hours)) {
    return { kind: "preset", hours };
  }
  if (plantNow && isoOk(start) && !end) return { kind: "custom", start, end: plantNow };
  return { kind: "preset", hours: 72 };
}

export function windowRange(
  win: GraphsWindow,
  plantNow: string | null,
  simStart: string | null,
): { start: string; end: string } | null {
  if (!plantNow) return null;
  if (win.kind === "custom") return win;
  if (win.kind === "all") return { start: simStart ?? plantNow, end: plantNow };
  return { start: hoursBack(plantNow, win.hours), end: plantNow };
}

export function writeGraphsParams(opts: {
  tags: string[];
  win: GraphsWindow;
  asset?: string | null;
  alerts?: boolean;
}): URLSearchParams {
  const p = new URLSearchParams();
  if (opts.tags.length) p.set("tags", opts.tags.join(","));
  if (opts.asset) p.set("asset", opts.asset);
  if (opts.win.kind === "preset") p.set("hours", String(opts.win.hours));
  else if (opts.win.kind === "all") p.set("all", "1");
  else {
    p.set("start", opts.win.start);
    p.set("end", opts.win.end);
  }
  if (opts.alerts === false) p.set("overlays", "0");
  return p;
}
