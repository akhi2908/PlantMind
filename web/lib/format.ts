// Formatting and the vocabulary of alert kinds (what the colours mean).

export function fmtTime(iso: string | Date | null | undefined, withSeconds = false): string {
  if (!iso) return "–";
  const d = typeof iso === "string" ? new Date(iso) : iso;
  const s = d.toISOString().replace("T", " ");
  return `${s.slice(0, withSeconds ? 19 : 16)} UTC`;
}

export function fmtDay(iso: string | Date): string {
  const d = typeof iso === "string" ? new Date(iso) : iso;
  return d.toISOString().slice(5, 10);
}

export function fmtDuration(seconds: number): string {
  const s = Math.round(Math.abs(seconds));
  const d = Math.floor(s / 86400);
  const h = Math.floor((s % 86400) / 3600);
  const m = Math.floor((s % 3600) / 60);
  if (d) return `${d} d ${h} h`;
  if (h) return `${h} h ${m} min`;
  return `${m} min`;
}

export function fmtNum(v: number | null | undefined, digits = 3): string {
  if (v === null || v === undefined || Number.isNaN(v)) return "–";
  const a = Math.abs(v);
  if (a >= 1000) return v.toFixed(0);
  return Number(v.toPrecision(digits)).toString();
}

export const pct = (v: number | null | undefined) => (v === null || v === undefined ? "–" : `${Math.round(v * 100)}%`);

export type AlertKind = "fault" | "control_loop" | "upstream" | "operator" | "data_quality";

export const KINDS: Record<AlertKind | "ok", { label: string; help: string }> = {
  fault: { label: "Fault", help: "Unexplained process deviation: may open a case" },
  control_loop: { label: "Control loop", help: "A control loop misbehaves (valve at a limit, oscillation)" },
  upstream: { label: "Upstream plant", help: "Explained by an event or alert in a feeding plant, not a fault here" },
  operator: { label: "Operator action", help: "Expected response to an operator setpoint or mode change" },
  data_quality: { label: "Data quality", help: "The measurement is bad (outage, stuck value, spikes)" },
  ok: { label: "Normal", help: "No active alerts" },
};

export const enc = (id: string) => encodeURIComponent(id);
