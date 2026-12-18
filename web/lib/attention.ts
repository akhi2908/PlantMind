// Role-weighted Attention for the home canvas. Names and geometry come from the plant API;
// nothing here is tied to one process.

import type { AlertKind } from "./format";
import type { CaseSummary, Kpi, PlantView, Proposal, WorkOrder } from "./types";

export type Role = "visitor" | "approver";
export type AttnKind = "proposal" | "case" | "fault" | "work_order" | "kpi" | "control_loop" | "upstream";
export type HeatBand = "crit" | "high" | "med" | "soft" | "low";

export type AttnItem = {
  id: string;
  kind: AttnKind;
  weight: "hard" | "soft";
  title: string;
  why: string;
  plant: string | null;
  severity: string | null;
  equipmentId: string | null;
  href: string;
  cta: string;
  pin: "fault" | "case" | "warn" | "upstream" | "proposal";
  band: number;
  sev: number;
  timeRank: number;
  order: number;
};

export type AttentionInput = {
  role: Role;
  plants: PlantView["plants"];
  kpis: Kpi[];
  cases: CaseSummary[];
  workOrders: WorkOrder[];
  proposals: Proposal[];
};

export type AttentionModel = {
  items: AttnItem[];
  quiet: boolean;
  counts: { offTarget: number; openCases: number; pending: number; activeFaults: number };
  kpis: Kpi[];
  heat: Record<string, number>;
};

export type Flow = { src: string; dst: string };

export type EquipShape = "valve" | "exchanger" | "compressor" | "reactor" | "tank" | "pump" | "vessel" | "box";

export function equipShape(cls: string | null | undefined): EquipShape {
  const c = (cls ?? "").toLowerCase();
  if (c.includes("valve")) return "valve";
  // Alias strings must stay process-agnostic (see tests/test_guards.py pack vocabulary).
  if (c.includes("exchanger") || c.includes("heater") || c.includes("boiler") || c.includes("reboiler")) {
    return "exchanger";
  }
  if (c.includes("compressor") || c.includes("blower") || c.includes("fan")) return "compressor";
  if (c.includes("reactor")) return "reactor";
  if (c.includes("tank") || c.includes("drum")) return "tank";
  if (c.includes("pump")) return "pump";
  if (c.includes("vessel") || c.includes("column") || c.includes("tower") || c.includes("scrubber")) {
    return "vessel";
  }
  return "box";
}

export type EqBox = {
  id: string;
  plantId: string;
  unitId: string;
  plantCode: string;
  label: string;
  localId: string;
  status: string;
  shape: EquipShape;
  valve: boolean;
  x: number;
  y: number;
  w: number;
  h: number;
  cx: number;
  cy: number;
};

export type Schematic = {
  width: number;
  height: number;
  boxes: EqBox[];
  pipes: { d: string; inferred: boolean; src: string; dst: string }[];
  links: { d: string; inferred: boolean; src: string; dst: string }[];
  titles: { x: number; y: number; text: string }[];
  unitLabels: { x: number; y: number; text: string }[];
  dividers: number[];
};

export type PlacedCard = AttnItem & { top: number; left: number; pinX: number; pinY: number };

export type HeatBlob = {
  id: string;
  cx: number;
  cy: number;
  rx: number;
  ry: number;
  band: HeatBand;
};

export const STAGE_W = 1200;
export const STAGE_H = 750;

const SEV: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3 };
const OPEN_CASE = new Set(["open", "investigating"]);
const OPEN_WO = new Set(["approved", "in_progress"]);
const BASE: Record<AttnKind, number> = {
  proposal: 1,
  case: 2,
  fault: 3,
  work_order: 4,
  kpi: 5,
  control_loop: 6,
  upstream: 7,
};

export function localId(id: string): string {
  const parts = id.split(":");
  return parts.length >= 3 ? parts.slice(2).join(":") : (parts[parts.length - 1] ?? id);
}

export function plantCodeOf(id: string | null | undefined): string | null {
  if (!id) return null;
  const parts = id.split(":");
  return parts.length >= 3 ? parts[1] : null;
}

export function isValve(cls: string | null | undefined): boolean {
  return (cls ?? "").toLowerCase().includes("valve");
}

export function kpiOff(k: Kpi): boolean {
  if (k.target == null || k.value == null) return false;
  return k.better === "higher" ? k.value < k.target * 0.97 : k.value > k.target * 1.03;
}

export function resolveFocus(
  plants: PlantView["plants"],
  focus: string,
): { equipmentId: string; tagId: string | null } | null {
  for (const p of plants)
    for (const u of p.units)
      for (const e of u.equipment) {
        if (e.id === focus) return { equipmentId: e.id, tagId: null };
        if (e.components.some((c) => c.id === focus)) return { equipmentId: e.id, tagId: null };
        if (e.tags.some((t) => t.id === focus)) return { equipmentId: e.id, tagId: focus };
      }
  return null;
}

function sevRank(s: string | null | undefined): number {
  return SEV[(s ?? "").toLowerCase()] ?? 4;
}

function timeRank(iso: string | null | undefined): number {
  if (!iso) return 0;
  const t = Date.parse(iso);
  return Number.isNaN(t) ? 0 : -t;
}

function bandOf(kind: AttnKind, role: Role): number {
  if (role === "approver" && kind === "proposal") return 0;
  if (role === "visitor" && kind === "case") return 0;
  if (role === "visitor" && kind === "fault") return 0.5;
  return BASE[kind];
}

function pinOf(kind: AttnKind): AttnItem["pin"] {
  if (kind === "fault") return "fault";
  if (kind === "case") return "case";
  if (kind === "upstream") return "upstream";
  if (kind === "control_loop" || kind === "kpi") return "warn";
  return "proposal";
}

function enc(id: string): string {
  return encodeURIComponent(id);
}

function makeItem(
  role: Role,
  partial: Omit<AttnItem, "weight" | "pin" | "band" | "sev" | "timeRank" | "order"> & {
    severity: string | null;
    when?: string | null;
  },
): AttnItem {
  const { when, ...rest } = partial;
  const hard = rest.kind === "proposal" || rest.kind === "case" || rest.kind === "fault" || rest.kind === "work_order";
  return {
    ...rest,
    weight: hard ? "hard" : "soft",
    pin: pinOf(rest.kind),
    band: bandOf(rest.kind, role),
    sev: sevRank(rest.severity),
    timeRank: timeRank(when),
    order: 0,
  };
}

function compare(a: AttnItem, b: AttnItem): number {
  if (a.band !== b.band) return a.band - b.band;
  if (a.sev !== b.sev) return a.sev - b.sev;
  if (a.timeRank !== b.timeRank) return a.timeRank - b.timeRank;
  return a.id.localeCompare(b.id);
}

function pinEquipment(plants: PlantView["plants"], id: string | null | undefined): string | null {
  if (!id) return null;
  return resolveFocus(plants, id)?.equipmentId ?? null;
}

function anchor(plants: PlantView["plants"], code: string): string | null {
  const p = plants.find((pl) => pl.code === code);
  if (!p) return null;
  const eqs = p.units.flatMap((u) => u.equipment);
  const pick =
    eqs.find((e) => !isValve(e.equipment_class) && (e.criticality === "high" || e.criticality === "critical")) ??
    eqs.find((e) => !isValve(e.equipment_class)) ??
    eqs[0];
  return pick?.id ?? null;
}

function take(items: AttnItem[]): AttnItem[] {
  const proposals = items.filter((i) => i.kind === "proposal");
  const rest = items.filter((i) => i.kind !== "proposal");
  const restCap = Math.max(4, 8 - proposals.length);
  const picked = [...proposals, ...rest.slice(0, restCap)];
  picked.sort(compare);
  picked.forEach((item, i) => {
    item.order = i;
  });
  return picked;
}

export function buildAttention(input: AttentionInput): AttentionModel {
  const { role, plants } = input;
  const items: AttnItem[] = [];
  const heat: Record<string, number> = {};
  const addHeat = (id: string | null, n: number) => {
    if (!id || n === 0) return;
    heat[id] = (heat[id] ?? 0) + n;
  };

  const caseById = new Map(input.cases.map((c) => [c.id, c]));
  let activeFaults = 0;

  for (const p of plants)
    for (const u of p.units)
      for (const e of u.equipment) {
        const faults = e.alerts.filter((a) => a.kind === "fault");
        activeFaults += faults.length;
        for (const a of faults) addHeat(e.id, a.severity === "critical" ? 5 : a.severity === "high" ? 4 : 2.5);
        if (faults.length) {
          const worst = [...faults].sort((a, b) => sevRank(a.severity) - sevRank(b.severity))[0];
          const node = faults.length === 1 ? worst.id : e.id;
          items.push(
            makeItem(role, {
              id: `fault:${e.id}`,
              kind: "fault",
              title: worst.message,
              why: `${localId(e.id)} · ${faults.length} active`,
              plant: p.code,
              severity: worst.severity,
              equipmentId: e.id,
              href: `/graph?node=${enc(node)}`,
              cta: "Open graph →",
            }),
          );
        }
        pushSoft(role, items, heat, e.id, p.code, e.alerts, "control_loop", 1.15, "Inspect →");
        pushSoft(role, items, heat, e.id, p.code, e.alerts, "upstream", 0.7, "View alerts →");
      }

  let openCases = 0;
  for (const c of input.cases) {
    if (!OPEN_CASE.has(c.status)) continue;
    openCases += 1;
    const equipmentId = c.equipment[0]?.id ?? null;
    c.equipment.forEach((e, i) => addHeat(e.id, i === 0 ? 3 : 1.5));
    items.push(
      makeItem(role, {
        id: c.id,
        kind: "case",
        title: c.title,
        why: c.equipment[0] ? `On ${c.equipment[0].label}` : "Open case",
        plant: c.plant ?? plantCodeOf(equipmentId),
        severity: null,
        equipmentId,
        href: `/cases?id=${enc(c.id)}`,
        cta: "Open case →",
        when: c.opened_at,
      }),
    );
  }

  for (const w of input.workOrders) {
    if (!OPEN_WO.has(w.status)) continue;
    const high = w.priority === "high" || w.priority === "critical";
    const equipmentId = w.targets.map((t) => pinEquipment(plants, t.id)).find((id) => id) ?? null;
    w.targets.forEach((t) => addHeat(pinEquipment(plants, t.id), high ? 3 : 0.8));
    if (!high) continue;
    const where = w.targets[0]?.label;
    items.push(
      makeItem(role, {
        id: w.id,
        kind: "work_order",
        title: w.title,
        why: where ? `${w.priority} · ${where}` : w.priority,
        plant: w.plant ?? plantCodeOf(equipmentId),
        severity: w.priority,
        equipmentId,
        href: "/work-orders",
        cta: "Work orders →",
        when: w.time,
      }),
    );
  }

  const pending = input.proposals.filter((p) => p.status === "pending");
  for (const p of pending) {
    const payload = p.payload ?? {};
    const raw =
      (typeof payload.equipment_id === "string" && payload.equipment_id) ||
      (typeof payload.tag_id === "string" && payload.tag_id) ||
      null;
    let equipmentId = pinEquipment(plants, raw);
    if (!equipmentId && p.case_id) equipmentId = caseById.get(p.case_id)?.equipment[0]?.id ?? null;
    addHeat(equipmentId, 2.6);
    const where = equipmentId ? localId(equipmentId) : null;
    const why =
      role === "visitor"
        ? where
          ? `Read only · ${where} · needs an approver`
          : "Read only · needs an approver"
        : where
          ? `Needs a decision · ${where}`
          : "Needs a decision";
    items.push(
      makeItem(role, {
        id: p.id,
        kind: "proposal",
        title: p.title,
        why,
        plant: plantCodeOf(equipmentId) ?? p.plant,
        severity: "high",
        equipmentId,
        href: `/approvals?id=${enc(p.id)}`,
        cta: "Review →",
        when: p.time,
      }),
    );
  }

  const off = input.kpis.filter(kpiOff);
  for (const k of off) {
    const equipmentId = anchor(plants, k.plant);
    addHeat(equipmentId, 1.6);
    const p = plants.find((pl) => pl.code === k.plant);
    const href = p ? `/plant?asset=${enc(p.id)}` : "/plant";
    for (const e of p?.units.flatMap((u) => u.equipment) ?? []) {
      if (e.id !== equipmentId && !isValve(e.equipment_class)) addHeat(e.id, 0.35);
    }
    items.push(
      makeItem(role, {
        id: `kpi:${k.id}`,
        kind: "kpi",
        title: k.name,
        why: "Off target",
        plant: k.plant,
        severity: null,
        equipmentId,
        href,
        cta: "Open plant →",
      }),
    );
  }

  for (const p of plants)
    for (const u of p.units)
      for (const e of u.equipment)
        if ((e.criticality === "high" || e.criticality === "critical") && heat[e.id]) heat[e.id] *= 1.1;

  items.sort(compare);
  const blocking = items.filter((i) => i.weight === "hard" && !(role === "visitor" && i.kind === "proposal"));
  const kpis = [...input.kpis].sort((a, b) => Number(kpiOff(b)) - Number(kpiOff(a)) || a.name.localeCompare(b.name));
  return {
    items: take(items),
    quiet: blocking.length === 0,
    counts: { offTarget: off.length, openCases, pending: pending.length, activeFaults },
    kpis,
    heat,
  };
}

function pushSoft(
  role: Role,
  items: AttnItem[],
  heat: Record<string, number>,
  equipmentId: string,
  plant: string | null,
  alerts: { id: string; kind: AlertKind; severity: string; message: string }[],
  kind: "control_loop" | "upstream",
  each: number,
  cta: string,
) {
  const list = alerts.filter((a) => a.kind === kind);
  for (const a of list) heat[equipmentId] = (heat[equipmentId] ?? 0) + each;
  if (!list.length) return;
  const worst = [...list].sort((a, b) => sevRank(a.severity) - sevRank(b.severity))[0];
  const href =
    kind === "control_loop"
      ? `/alerts?kind=control_loop&active=1${plant ? `&plant=${enc(plant)}` : ""}`
      : `/alerts?kind=upstream&active=1${plant ? `&plant=${enc(plant)}` : ""}`;
  items.push(
    makeItem(role, {
      id: `${kind}:${equipmentId}`,
      kind,
      title: worst.message,
      why: localId(equipmentId),
      plant,
      severity: worst.severity,
      equipmentId,
      href,
      cta,
    }),
  );
}

function scoreBand(score: number): HeatBand {
  if (score >= 4.6) return "crit";
  if (score >= 2.8) return "high";
  if (score >= 2) return "med";
  if (score >= 0.55) return "soft";
  return "low";
}

export function heatBlobs(heat: Record<string, number>, boxes: EqBox[], quiet: boolean): HeatBlob[] {
  const byId = new Map(boxes.map((b) => [b.id, b]));
  const rx: Record<HeatBand, number> = { crit: 78, high: 64, med: 52, soft: 42, low: 30 };
  const out: HeatBlob[] = [];
  for (const [id, score] of Object.entries(heat)) {
    if (score <= 0) continue;
    const b = byId.get(id);
    if (!b) continue;
    let band = scoreBand(score);
    if (quiet && (band === "crit" || band === "high" || band === "med")) band = "soft";
    out.push({ id, cx: b.cx, cy: b.cy, rx: rx[band], ry: rx[band] * 0.72, band });
  }
  return out;
}

type Plant = PlantView["plants"][number];
type Unit = Plant["units"][number];
type Eq = Unit["equipment"][number];

export function layoutSchematic(plants: PlantView["plants"], flows: Flow[], hot: ReadonlySet<string>): Schematic {
  const width = STAGE_W;
  const height = STAGE_H;
  const live = plants.filter((p) => p.units.some((u) => u.equipment.length));
  const boxes: EqBox[] = [];
  const titles: Schematic["titles"] = [];
  const unitLabels: Schematic["unitLabels"] = [];
  const dividers: number[] = [];
  if (!live.length) return { width, height, boxes, pipes: [], links: [], titles, unitLabels, dividers };

  const gap = 28;
  const inner = width - 24;
  const plantW = (inner - gap * (live.length - 1)) / live.length;

  live.forEach((p, pi) => {
    const x0 = 12 + pi * (plantW + gap);
    if (pi > 0) dividers.push(x0 - gap / 2);
    titles.push({ x: x0 + 8, y: 26, text: `${p.code ?? ""} · ${p.label}`.replace(/^ · /, "") });
    const units = p.units.filter((u) => u.equipment.length);
    const header = 42;
    const rowH = (height - header - 18) / Math.max(units.length, 1);
    units.forEach((u, ui) => {
      const uy = header + ui * rowH;
      unitLabels.push({ x: x0 + 8, y: uy + 12, text: u.label });
      placeUnit(p, u, x0, uy + 16, plantW, rowH - 20, hot, boxes);
    });
  });

  return { width, height, boxes, pipes: pipesFor(boxes, plants, flows), links: graphLinks(boxes, plants, flows), titles, unitLabels, dividers };
}

function placeUnit(
  p: Plant,
  u: Unit,
  x0: number,
  y0: number,
  plantW: number,
  rowH: number,
  hot: ReadonlySet<string>,
  boxes: EqBox[],
) {
  const majors = u.equipment.filter((e) => !isValve(e.equipment_class));
  const valves = u.equipment.filter((e) => isValve(e.equipment_class) && (majors.length === 0 || hot.has(e.id)));
  const row: { eq: Eq; valve: boolean }[] = majors.length
    ? majors.map((eq) => ({ eq, valve: false }))
    : valves.slice(0, 6).map((eq) => ({ eq, valve: true }));
  const dots = majors.length ? valves.slice(0, 6) : [];
  if (!row.length) return;
  const gapX = 10;
  const avail = plantW - 16;
  const boxW = Math.min(row[0].valve ? 72 : 132, (avail - gapX * (row.length - 1)) / row.length);
  const valveRow = dots.length ? 22 : 0;
  const boxH = Math.min(row[0].valve ? 36 : 62, Math.max(32, rowH - valveRow - 6));
  const rowW = row.length * boxW + (row.length - 1) * gapX;
  let x = x0 + Math.max(8, (plantW - rowW) / 2);
  const y = y0 + Math.max(0, (rowH - valveRow - boxH) / 2);
  for (const item of row) {
    pushBox(boxes, p, u.id, item.eq, item.valve, x, y, boxW, boxH);
    x += boxW + gapX;
  }
  if (dots.length) {
    const dw = 30;
    const dotsW = dots.length * dw + (dots.length - 1) * 6;
    let dx = x0 + Math.max(8, (plantW - dotsW) / 2);
    const dy = y + boxH + 4;
    for (const eq of dots) {
      pushBox(boxes, p, u.id, eq, true, dx, dy, 26, 14);
      dx += dw + 6;
    }
  }
}

function pushBox(boxes: EqBox[], p: Plant, unitId: string, eq: Eq, valve: boolean, x: number, y: number, w: number, h: number) {
  boxes.push({
    id: eq.id,
    plantId: p.id,
    unitId,
    plantCode: p.code,
    label: eq.label,
    localId: localId(eq.id),
    status: eq.status,
    shape: valve ? "valve" : equipShape(eq.equipment_class),
    valve,
    x,
    y,
    w,
    h,
    cx: x + w / 2,
    cy: y + h / 2,
  });
}

type Pair = { a: EqBox; b: EqBox; inferred: boolean };

function linkPairs(boxes: EqBox[], plants: PlantView["plants"], flows: Flow[]): Pair[] {
  const byId = new Map(boxes.map((b) => [b.id, b]));
  const unitIds = new Set(boxes.map((b) => b.unitId));
  const plantIds = new Set(boxes.map((b) => b.plantId));
  const chosen: Pair[] = [];
  const seen = new Set<string>();
  const endBox = (id: string, which: "src" | "dst"): EqBox | undefined => {
    const direct = byId.get(id);
    if (direct) return direct;
    const list = unitIds.has(id)
      ? boxes.filter((b) => b.unitId === id)
      : plantIds.has(id)
        ? boxes.filter((b) => b.plantId === id)
        : [];
    const row = list.filter((b) => !b.valve);
    const use = row.length ? row : list;
    return which === "src" ? use[use.length - 1] : use[0];
  };
  const add = (a: EqBox | undefined, b: EqBox | undefined, inferred: boolean) => {
    if (!a || !b || a.id === b.id) return;
    const key = `${a.id}>${b.id}`;
    if (seen.has(key)) return;
    seen.add(key);
    chosen.push({ a, b, inferred });
  };
  const joined = (left: string, right: string) =>
    chosen.some((e) => (e.a.unitId === left && e.b.unitId === right) || (e.a.unitId === right && e.b.unitId === left));

  for (const f of flows) add(endBox(f.src, "src"), endBox(f.dst, "dst"), false);
  for (const p of plants)
    for (const u of p.units) {
      const row = boxes.filter((b) => b.unitId === u.id && !b.valve);
      const use = row.length ? row : boxes.filter((b) => b.unitId === u.id);
      for (let i = 0; i < use.length - 1; i++) add(use[i], use[i + 1], true);
    }
  for (const p of plants) {
    const units = p.units.filter((u) => boxes.some((b) => b.unitId === u.id));
    for (let i = 0; i < units.length - 1; i++) {
      if (joined(units[i].id, units[i + 1].id)) continue;
      add(endBox(units[i].id, "src"), endBox(units[i + 1].id, "dst"), true);
    }
  }
  return chosen;
}

function outLanes(pairs: Pair[]): number[] {
  const groups = new Map<string, number[]>();
  pairs.forEach((e, i) => {
    const list = groups.get(e.a.id) ?? [];
    list.push(i);
    groups.set(e.a.id, list);
  });
  const lane = pairs.map(() => 0);
  for (const idxs of groups.values()) idxs.forEach((i, k) => { lane[i] = k - (idxs.length - 1) / 2; });
  return lane;
}

function pipesFor(boxes: EqBox[], plants: PlantView["plants"], flows: Flow[]): Schematic["pipes"] {
  const pairs = linkPairs(boxes, plants, flows);
  const lane = outLanes(pairs);
  return pairs.map((e, i) => ({
    d: edgePath(e.a, e.b, lane[i]),
    inferred: e.inferred,
    src: e.a.id,
    dst: e.b.id,
  }));
}

export function shapeBounds(b: EqBox): { x: number; y: number; w: number; h: number } {
  const { x, y, w, h, cx, cy, shape } = b;
  // Leave top/bottom margin so tag + type caption sit outside the glyph.
  if (shape === "exchanger") {
    // Horizontal shell-and-tube: flatter cylinder, not a tall capsule.
    return { x: x + 2, y: y + 16, w: w - 4, h: Math.max(16, h - 32) };
  }
  if (shape === "reactor") {
    // Jacketed vertical: a bit wider than a plain vessel.
    const rw = 34;
    return { x: cx - rw / 2, y: y + 13, w: rw, h: Math.max(24, h - 26) };
  }
  if (shape === "compressor") {
    const r = Math.min(17, Math.min(w, h) * 0.26);
    const left = cx - 6 - r;
    const right = x + w - 8;
    return { x: left, y: cy - r, w: Math.max(r * 2, right - left), h: r * 2 };
  }
  if (shape === "tank") {
    // Vertical bulk tank (not a horizontal drum — that read as another exchanger).
    const rw = 44;
    return { x: cx - rw / 2, y: y + 13, w: rw, h: Math.max(24, h - 26) };
  }
  if (shape === "pump") {
    const r = Math.min(13, Math.min(w, h) * 0.2);
    const left = cx - 10 - r;
    const right = x + w - 12;
    return { x: left, y: cy - r - 2, w: Math.max(r * 2, right - left), h: r * 2 + 6 };
  }
  if (shape === "vessel") {
    const rw = 36;
    return { x: cx - rw / 2, y: y + 13, w: rw, h: Math.max(24, h - 26) };
  }
  if (shape === "box") {
    return { x: x + 6, y: y + 13, w: Math.max(24, w - 12), h: Math.max(18, h - 26) };
  }
  return { x, y, w, h };
}

function rotatingBody(o: { x: number; y: number; w: number; h: number }, shape: EquipShape): { cx: number; cy: number; r: number } {
  const r = shape === "pump" ? Math.min(o.w, Math.max(8, o.h - 6)) / 2 : o.h / 2;
  return { cx: o.x + r, cy: o.y + r, r };
}

export function graphNode(b: EqBox): { x: number; y: number; r: number } {
  const o = shapeBounds(b);
  const r = b.valve ? 6 : 7;
  if (b.shape === "compressor" || b.shape === "pump") {
    const body = rotatingBody(o, b.shape);
    return { x: body.cx, y: body.cy, r };
  }
  return { x: o.x + o.w / 2, y: o.y + o.h / 2, r };
}

function boundary(from: EqBox, to: EqBox): { x: number; y: number } {
  const o = shapeBounds(from);
  const t = shapeBounds(to);
  const tx = t.x + t.w / 2;
  const ty = t.y + t.h / 2;
  if (from.shape === "compressor" || from.shape === "pump") {
    const { cx, cy, r } = rotatingBody(o, from.shape);
    const dx = tx - cx;
    const dy = ty - cy;
    if (dx > r && Math.abs(dx) >= Math.abs(dy)) return { x: o.x + o.w, y: cy };
    const len = Math.hypot(dx, dy) || 1;
    return { x: cx + (dx / len) * r, y: cy + (dy / len) * r };
  }
  const ocx = o.x + o.w / 2;
  const ocy = o.y + o.h / 2;
  const dx = tx - ocx;
  const dy = ty - ocy;
  if (Math.abs(dx) >= Math.abs(dy)) return { x: ocx + Math.sign(dx || 1) * (o.w / 2), y: ocy };
  return { x: ocx, y: ocy + Math.sign(dy || 1) * (o.h / 2) };
}

function edgePath(a: EqBox, b: EqBox, lane: number): string {
  const s = boundary(a, b);
  const t = boundary(b, a);
  const ao = shapeBounds(a);
  const leaveVert = Math.abs(s.y - ao.y) < 1.5 || Math.abs(s.y - (ao.y + ao.h)) < 1.5;
  const n = (v: number) => (Math.round(v * 10) / 10).toString();
  const shift = lane * 18;
  if (!leaveVert && Math.abs(s.y - t.y) < 8) return `M ${n(s.x)} ${n(s.y)} H ${n(t.x)}`;
  if (leaveVert && Math.abs(s.x - t.x) < 8) return `M ${n(s.x)} ${n(s.y)} V ${n(t.y)}`;
  if (leaveVert) {
    const mid = (s.y + t.y) / 2 + shift;
    return `M ${n(s.x)} ${n(s.y)} V ${n(mid)} H ${n(t.x)} V ${n(t.y)}`;
  }
  const mid = (s.x + t.x) / 2 + shift;
  return `M ${n(s.x)} ${n(s.y)} H ${n(mid)} V ${n(t.y)} H ${n(t.x)}`;
}

function nodeR(b: EqBox): number {
  return graphNode(b).r;
}

/** Graph edges meet the node discs. Feeds win; a unit with no feed still joins its neighbour so nothing floats. */
function graphLinks(boxes: EqBox[], plants: PlantView["plants"], flows: Flow[]): Schematic["links"] {
  const chosen = linkPairs(boxes, plants, flows);
  const into = new Map<string, number[]>();
  chosen.forEach((e, i) => {
    const list = into.get(e.b.id) ?? [];
    list.push(i);
    into.set(e.b.id, list);
  });
  const laneOf = new Map<number, { lane: number; count: number }>();
  for (const idxs of into.values()) idxs.forEach((i, k) => laneOf.set(i, { lane: k, count: idxs.length }));

  return chosen.map((e, i) => ({
    d: rimPath(e.a, e.b, laneOf.get(i) ?? { lane: 0, count: 1 }),
    inferred: e.inferred,
    src: e.a.id,
    dst: e.b.id,
  }));
}

function rimPath(a: EqBox, b: EqBox, slot: { lane: number; count: number }): string {
  const ra = nodeR(a);
  const rb = nodeR(b);
  const pa = graphNode(a);
  const pb = graphNode(b);
  const dx = pb.x - pa.x;
  const dy = pb.y - pa.y;
  const n = (v: number) => (Math.round(v * 10) / 10).toString();
  const spread = slot.count <= 1 ? 0 : (slot.lane - (slot.count - 1) / 2) * 0.5;
  const ang = Math.atan2(dy, dx) + spread;
  const x1 = pa.x + Math.cos(ang) * ra;
  const y1 = pa.y + Math.sin(ang) * ra;
  const x2 = pb.x - Math.cos(ang) * rb;
  const y2 = pb.y - Math.sin(ang) * rb;
  if (Math.abs(dy) <= 22 || Math.abs(dx) <= 22 || Math.abs(spread) < 0.05) {
    return `M ${n(x1)} ${n(y1)} L ${n(x2)} ${n(y2)}`;
  }
  if (Math.abs(dx) >= Math.abs(dy)) {
    const mid = (x1 + x2) / 2;
    if (Math.abs(mid - x1) < 18 || Math.abs(mid - x2) < 18) return `M ${n(x1)} ${n(y1)} L ${n(x2)} ${n(y2)}`;
    return `M ${n(x1)} ${n(y1)} H ${n(mid)} V ${n(y2)} H ${n(x2)}`;
  }
  const mid = (y1 + y2) / 2;
  if (Math.abs(mid - y1) < 18 || Math.abs(mid - y2) < 18) return `M ${n(x1)} ${n(y1)} L ${n(x2)} ${n(y2)}`;
  return `M ${n(x1)} ${n(y1)} V ${n(mid)} H ${n(x2)} V ${n(y2)}`;
}

const CARD_W = 26;
const CARD_H = 18;

export function placeCards(items: AttnItem[], boxes: EqBox[], width: number, height: number): PlacedCard[] {
  const byId = new Map(boxes.map((b) => [b.id, b]));
  const placed: { top: number; left: number; w: number; h: number }[] = [];
  return items.map((item, index) => {
    const box = item.equipmentId ? byId.get(item.equipmentId) : undefined;
    const pinX = box ? (box.cx / width) * 100 : 8 + (index % 3) * 28;
    const pinY = box ? (box.cy / height) * 100 : 78;
    const raw = box
      ? [
          { top: pinY - CARD_H - 3, left: pinX - CARD_W - 1 },
          { top: pinY - CARD_H - 3, left: pinX + 2 },
          { top: pinY + 3, left: pinX - CARD_W - 1 },
          { top: pinY + 3, left: pinX + 2 },
          { top: pinY - CARD_H / 2, left: pinX - CARD_W - 4 },
          { top: pinY - CARD_H / 2, left: pinX + 4 },
        ]
      : [{ top: 8 + Math.floor(index / 3) * (CARD_H + 2), left: 2 + (index % 3) * (CARD_W + 2) }];
    let best = { top: 8, left: 2 };
    let bestScore = Infinity;
    raw.forEach((c, i) => {
      const top = clamp(c.top, 2, 100 - CARD_H - 1);
      const left = clamp(c.left, 1, 100 - CARD_W - 1);
      const rect = { top, left, w: CARD_W, h: CARD_H };
      const overlap = placed.reduce((sum, other) => sum + overlapArea(rect, other), 0);
      const penalty = Math.abs(top - c.top) + Math.abs(left - c.left);
      const score = overlap * 20 + penalty + i * 0.05;
      if (score < bestScore) {
        bestScore = score;
        best = { top, left };
      }
    });
    placed.push({ ...best, w: CARD_W, h: CARD_H });
    return { ...item, top: best.top, left: best.left, pinX, pinY };
  });
}

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function overlapArea(
  a: { top: number; left: number; w: number; h: number },
  b: { top: number; left: number; w: number; h: number },
): number {
  const x = Math.max(0, Math.min(a.left + a.w, b.left + b.w) - Math.max(a.left, b.left));
  const y = Math.max(0, Math.min(a.top + a.h, b.top + b.h) - Math.max(a.top, b.top));
  return x * y;
}

/** Keep pins and heat that sit on the selected element's equipment. */
export function applyFocus(model: AttentionModel, equipmentIds: ReadonlySet<string> | null): AttentionModel {
  if (!equipmentIds) return model;
  const heat: Record<string, number> = {};
  for (const [id, score] of Object.entries(model.heat)) if (equipmentIds.has(id)) heat[id] = score;
  return { ...model, heat, items: model.items.filter((i) => i.equipmentId != null && equipmentIds.has(i.equipmentId)) };
}
