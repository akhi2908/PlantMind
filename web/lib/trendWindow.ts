// Trend window for a tag plot. Presets count back from the plant clock. "All" and a custom
// range use an explicit start and end, still capped by the clock on the server.

export const PRESETS: { hours: number; label: string }[] = [
  { hours: 6, label: "6 h" },
  { hours: 24, label: "24 h" },
  { hours: 72, label: "3 d" },
  { hours: 24 * 7, label: "7 d" },
  { hours: 24 * 30, label: "30 d" },
];

export function resampleMinutes(spanHours: number): number {
  if (spanHours > 24 * 30) return 120;
  if (spanHours > 24 * 7) return 60;
  if (spanHours > 72) return 30;
  return 10;
}

/** `datetime-local` value, read as UTC (plant time), not the browser's zone. */
export function toUtcInput(iso: string | null | undefined): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return d.toISOString().slice(0, 16);
}

export function fromUtcInput(value: string): string | null {
  if (!value) return null;
  const d = new Date(value.length === 16 ? `${value}:00Z` : value.endsWith("Z") ? value : `${value}Z`);
  return Number.isNaN(d.getTime()) ? null : d.toISOString();
}

export function hoursBack(endIso: string, hours: number): string {
  return new Date(Date.parse(endIso) - hours * 3600000).toISOString();
}

export function spanHours(startIso: string, endIso: string): number {
  return Math.max(0, (Date.parse(endIso) - Date.parse(startIso)) / 3600000);
}

export function trendPath(tagId: string, opts: { hours?: number; start?: string; end?: string }): string {
  const q = new URLSearchParams({ tag_id: tagId });
  if (opts.start) {
    q.set("start", opts.start);
    if (opts.end) q.set("end", opts.end);
    const end = opts.end ?? opts.start;
    q.set("resample_minutes", String(resampleMinutes(spanHours(opts.start, end) || 24 * 90)));
  } else {
    const hours = opts.hours ?? 72;
    q.set("hours", String(hours));
    q.set("resample_minutes", String(resampleMinutes(hours)));
  }
  return `/trend?${q}`;
}

export function alertOverlaps(time: string, clearedAt: string | null | undefined, startMs: number, endMs: number): boolean {
  const t = Date.parse(time);
  if (Number.isNaN(t)) return false;
  const c = clearedAt ? Date.parse(clearedAt) : endMs;
  const end = Number.isNaN(c) ? endMs : c;
  return t <= endMs && end >= startMs;
}
