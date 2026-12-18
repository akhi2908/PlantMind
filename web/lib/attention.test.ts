import assert from "node:assert/strict";

function pathEnds(d: string): [{ x: number; y: number }, { x: number; y: number }] {
  const tokens = d.match(/[MLHV]|-?\d+(?:\.\d+)?/g) ?? [];
  let x = 0;
  let y = 0;
  let sx = 0;
  let sy = 0;
  let first = true;
  for (let i = 0; i < tokens.length;) {
    const t = tokens[i];
    if (t === "M" || t === "L") {
      x = Number(tokens[i + 1]);
      y = Number(tokens[i + 2]);
      i += 3;
    } else if (t === "H") {
      x = Number(tokens[i + 1]);
      i += 2;
    } else if (t === "V") {
      y = Number(tokens[i + 1]);
      i += 2;
    } else i += 1;
    if (first) {
      sx = x;
      sy = y;
      first = false;
    }
  }
  return [{ x: sx, y: sy }, { x, y }];
}
import { applyFocus, buildAttention, equipShape, kpiOff, layoutSchematic, placeCards, resolveFocus, shapeBounds, type AttentionInput } from "./attention";
import {
  alertTouchesScope,
  buildHierarchy,
  caseInScope,
  caseTouchesScope,
  findNode,
  focusEquipment,
  orderInScope,
  orderTouchesScope,
  workScope,
} from "./hierarchy";
import type { CaseSummary, Kpi, PlantView, Proposal, WorkOrder } from "./types";

const plants: PlantView["plants"] = [
  {
    id: "plant:AA",
    code: "AA",
    label: "Line A",
    units: [
      {
        id: "unit:AA:one",
        label: "Area one",
        equipment: [
          {
            id: "eq:AA:A-1",
            label: "Box A1",
            equipment_class: "vessel",
            criticality: "high",
            components: [{ id: "comp:AA:A-1/part", label: "Part" }],
            tags: [],
            alerts: [{ id: "alert:ALR-000001", kind: "fault", severity: "critical", message: "Box A1 moved" }],
            status: "fault",
          },
          {
            id: "eq:AA:V-1",
            label: "Box V1",
            equipment_class: "control_valve",
            criticality: "low",
            components: [],
            tags: [{ id: "tag:AA:T-1", tag: "T-1", description: "T", units: "x", role: "PV", series_key: "AA:T-1", range_lo: null, range_hi: null }],
            alerts: [],
            status: "ok",
          },
        ],
      },
      {
        id: "unit:AA:two",
        label: "Area two",
        equipment: [
          {
            id: "eq:AA:A-2",
            label: "Box A2",
            equipment_class: "vessel",
            criticality: "medium",
            components: [],
            tags: [],
            alerts: [{ id: "alert:ALR-000002", kind: "control_loop", severity: "medium", message: "Loop on A2" }],
            status: "control_loop",
          },
        ],
      },
    ],
  },
];

function kpi(partial: Partial<Kpi> & Pick<Kpi, "id" | "name">): Kpi {
  return {
    plant: "AA",
    description: null,
    category: "production",
    units: "x",
    better: "higher",
    target: 100,
    value: 100,
    series: [],
    ...partial,
  };
}

function proposal(id: string, title: string): Proposal {
  return {
    id,
    type: "proposal",
    label: title,
    plant: null,
    time: "2026-12-16T12:00:00+00:00",
    kind: "work_order",
    title,
    reason: "because",
    status: "pending",
    payload: { equipment_id: "eq:AA:A-2" },
    estimated_cost: null,
    requested_by: "agent",
    decided_by: null,
    decided_at: null,
    expires_at: null,
    applied_at: null,
    confidence: 0.5,
    case_id: null,
    work_order_id: null,
  };
}

function caseItem(): CaseSummary {
  return {
    id: "case:CASE-000001",
    title: "Open item",
    status: "open",
    summary: null,
    opened_at: "2026-12-16T11:00:00+00:00",
    closed_at: null,
    confidence: 0.8,
    source: "analytic",
    plant: "AA",
    equipment: [{ id: "eq:AA:A-1", label: "Box A1" }],
    suspected_failure_modes: [],
    remaining_life: null,
    evidence_count: 1,
  };
}

function base(over: Partial<AttentionInput> = {}): AttentionInput {
  return { role: "visitor", plants, kpis: [], cases: [], workOrders: [], proposals: [], ...over };
}

const visitor = buildAttention(base({ proposals: [proposal("prop:PRP-000001", "Change a limit")] }));
assert.equal(visitor.quiet, false);
assert.equal(visitor.items.filter((i) => i.kind === "proposal").length, 1);
assert.equal(visitor.items[0].kind, "fault");
assert.ok(visitor.items[0].href.startsWith("/graph?node="));
assert.ok(visitor.items.map((i) => i.kind).indexOf("fault") < visitor.items.map((i) => i.kind).indexOf("proposal"));

const approver = buildAttention(base({ role: "approver", proposals: [proposal("prop:PRP-000001", "Change a limit")] }));
assert.equal(approver.quiet, false);
assert.equal(approver.items[0].kind, "proposal");
assert.equal(approver.items[0].href, "/approvals?id=prop%3APRP-000001");

const withCase = buildAttention(base({ role: "visitor", cases: [caseItem()], proposals: [proposal("prop:PRP-000002", "Another")] }));
assert.equal(withCase.quiet, false);
assert.equal(withCase.items[0].kind, "case");
assert.equal(withCase.items[0].href, "/cases?id=case%3ACASE-000001");
const kinds = withCase.items.map((i) => i.kind);
assert.ok(kinds.indexOf("case") < kinds.indexOf("fault"));
assert.ok(kinds.indexOf("fault") < kinds.indexOf("proposal"));

const calm = plants.map((p) => ({
  ...p,
  units: p.units.map((u) => ({
    ...u,
    equipment: u.equipment.map((e) => ({
      ...e,
      alerts: e.alerts.filter((a) => a.kind !== "fault"),
      status: e.alerts.some((a) => a.kind === "control_loop") ? "control_loop" as const : "ok" as const,
    })),
  })),
}));
const quiet = buildAttention(base({ plants: calm }));
assert.equal(quiet.quiet, true);
assert.ok(quiet.items.every((i) => i.weight === "soft"));
const visitorClear = buildAttention(base({ plants: calm, proposals: [proposal("prop:PRP-000009", "Read only change")] }));
assert.equal(visitorClear.quiet, true, "visitor clear ignores proposals they cannot decide");
assert.equal(visitorClear.items.filter((i) => i.kind === "proposal").length, 1);
assert.equal(quiet.items[0].kind, "control_loop");
assert.ok(quiet.items[0].href.includes("kind=control_loop"));

const off = kpi({ id: "k1", name: "Output", value: 90, target: 100, better: "higher" });
const on = kpi({ id: "k2", name: "Other", value: 100, target: 100, better: "higher" });
assert.equal(kpiOff(off), true);
assert.equal(kpiOff(on), false);
const kpiModel = buildAttention(base({ kpis: [on, off] }));
assert.equal(kpiModel.counts.offTarget, 1);
assert.equal(kpiModel.kpis[0].id, "k1");
assert.equal(kpiModel.items.find((i) => i.kind === "kpi")?.weight, "soft");

const wo: WorkOrder = {
  id: "wo:WO-000001",
  type: "work_order",
  label: "Job",
  plant: "AA",
  time: "2026-12-16T10:00:00+00:00",
  title: "Inspect box",
  status: "approved",
  priority: "high",
  description: null,
  finding: null,
  cost: null,
  closed_at: null,
  targets: [{ id: "tag:AA:T-1", type: "tag", label: "T-1", plant: "AA", time: null }],
  case_id: "case:CASE-000001",
  source: "agent",
};
const woModel = buildAttention(base({ workOrders: [wo] }));
const card = woModel.items.find((i) => i.kind === "work_order");
assert.equal(card?.equipmentId, "eq:AA:V-1");
assert.equal(card?.href, "/work-orders");

assert.deepEqual(resolveFocus(plants, "comp:AA:A-1/part"), { equipmentId: "eq:AA:A-1", tagId: null });
assert.deepEqual(resolveFocus(plants, "tag:AA:T-1"), { equipmentId: "eq:AA:V-1", tagId: "tag:AA:T-1" });

const schematic = layoutSchematic(plants, [{ src: "unit:AA:one", dst: "unit:AA:two" }], new Set(["eq:AA:V-1"]));
const ids = schematic.boxes.map((b) => b.id).sort();
assert.deepEqual(ids, ["eq:AA:A-1", "eq:AA:A-2", "eq:AA:V-1"]);
assert.ok(schematic.pipes.some((p) => !p.inferred));
assert.equal(schematic.links.filter((l) => !l.inferred).length, 1);
const link = schematic.links.find((l) => l.src === "eq:AA:A-1" && l.dst === "eq:AA:A-2");
assert.ok(link);
const a1 = schematic.boxes.find((b) => b.id === "eq:AA:A-1")!;
const a2 = schematic.boxes.find((b) => b.id === "eq:AA:A-2")!;
const nums = link!.d.match(/-?\d+(\.\d+)?/g)!.map(Number);
assert.ok(Math.hypot(nums[0] - a1.cx, nums[1] - a1.cy) < a1.w / 2);
assert.ok(Math.hypot(nums[nums.length - 2] - a2.cx, nums[nums.length - 1] - a2.cy) < a2.w / 2);
const pipe = schematic.pipes.find((p) => p.src === "eq:AA:A-1" && p.dst === "eq:AA:A-2");
assert.ok(pipe);
const ends = pathEnds(pipe!.d);
const near = (box: typeof a1, x: number, y: number) => {
  const o = shapeBounds(box);
  return x >= o.x - 1.5 && x <= o.x + o.w + 1.5 && y >= o.y - 1.5 && y <= o.y + o.h + 1.5;
};
assert.ok(near(a1, ends[0].x, ends[0].y), pipe!.d);
assert.ok(near(a2, ends[1].x, ends[1].y), pipe!.d);
const lone = layoutSchematic(
  [
    {
      id: "plant:AA", code: "AA", label: "Line A",
      units: ["one", "two", "three"].map((id) => ({
        id: `unit:AA:${id}`,
        label: id,
        equipment: [{
          id: `eq:AA:${id}`, label: id, equipment_class: "vessel", criticality: "low",
          components: [], tags: [], alerts: [], status: "ok" as const,
        }],
      })),
    },
  ],
  [{ src: "unit:AA:one", dst: "unit:AA:three" }],
  new Set(),
);
assert.equal(lone.links.some((l) => l.src === "eq:AA:two" || l.dst === "eq:AA:two"), true);
assert.equal(lone.pipes.some((p) => p.src === "eq:AA:two" || p.dst === "eq:AA:two"), true);
assert.equal(new Set(lone.links.map((l) => `${l.src}>${l.dst}`)).size, lone.links.length);
assert.equal(new Set(lone.pipes.map((p) => `${p.src}>${p.dst}`)).size, lone.pipes.length);
assert.equal(schematic.boxes.find((b) => b.id === "eq:AA:A-1")?.shape, "vessel");
assert.equal(schematic.boxes.find((b) => b.id === "eq:AA:V-1")?.shape, "valve");
const shaped = layoutSchematic(
  [
    {
      id: "plant:AA", code: "AA", label: "Line A",
      units: [{
        id: "unit:AA:one",
        label: "one",
        equipment: [
          ["E-1", "heat_exchanger"],
          ["K-1", "compressor"],
          ["R-1", "reactor"],
          ["T-1", "storage_tank"],
          ["P-1", "pump"],
        ].map(([id, equipment_class]) => ({
          id: `eq:AA:${id}`,
          label: id,
          equipment_class,
          criticality: "low" as const,
          components: [],
          tags: [],
          alerts: [],
          status: "ok" as const,
        })),
      }],
    },
  ],
  [],
  new Set(),
);
const shapeOf = (id: string) => shaped.boxes.find((b) => b.id === `eq:AA:${id}`)?.shape;
assert.equal(shapeOf("E-1"), "exchanger");
assert.equal(shapeOf("K-1"), "compressor");
assert.equal(shapeOf("R-1"), "reactor");
assert.equal(shapeOf("T-1"), "tank");
assert.equal(shapeOf("P-1"), "pump");
assert.equal(equipShape("shell_and_tube_exchanger"), "exchanger");
assert.equal(equipShape("steam_boiler"), "exchanger");
assert.equal(equipShape("feed_heater"), "exchanger");
assert.equal(equipShape("process_column"), "column");
assert.equal(equipShape("knockout_drum"), "tank");
assert.equal(equipShape("centrifugal_blower"), "compressor");
assert.equal(equipShape("mystery_skid"), "generic");
assert.equal(shaped.pipes.length >= 4, true);
const placed = placeCards(withCase.items, schematic.boxes, schematic.width, schematic.height);
for (const c of placed) {
  assert.ok(c.top >= 0 && c.top <= 82, `top ${c.top}`);
  assert.ok(c.left >= 0 && c.left <= 74, `left ${c.left}`);
  assert.ok(c.pinX >= 0 && c.pinX <= 100);
}

const view: PlantView = {
  plant_time: "2026-12-16T00:00:00+00:00",
  sites: [{ id: "site:demo", label: "Demo root", location: "Here", plant_ids: ["plant:AA"] }],
  plants,
};
const roots = buildHierarchy(view);
assert.equal(roots[0].level, "site");
assert.equal(roots[0].children[0].id, "plant:AA");
assert.equal(findNode(roots, "tag:AA:T-1")?.equipmentId, "eq:AA:V-1");
assert.equal(findNode(roots, "comp:AA:A-1/part")?.level, "component");
const unitFocus = focusEquipment(findNode(roots, "unit:AA:one"));
assert.equal(unitFocus?.has("eq:AA:A-1"), true);
assert.equal(unitFocus?.has("eq:AA:A-2"), false);
const narrowed = applyFocus(withCase, unitFocus);
assert.ok(narrowed.items.some((i) => i.kind === "fault"));
assert.equal(narrowed.items.some((i) => i.equipmentId === "eq:AA:A-2"), false);

const siteScope = workScope(roots[0]);
assert.equal(siteScope.plants.has("AA"), true);
assert.equal(caseInScope({ status: "open", plant: "AA", equipment: [{ id: "eq:AA:A-1" }] }, siteScope), true);
assert.equal(caseInScope({ status: "closed", plant: "AA", equipment: [{ id: "eq:AA:A-1" }] }, siteScope), false);
const unitScope = workScope(findNode(roots, "unit:AA:one")!);
assert.equal(caseInScope({ status: "investigating", plant: "AA", equipment: [{ id: "eq:AA:A-2" }] }, unitScope), false);
assert.equal(orderInScope({ status: "in_progress", plant: "AA", targets: [{ id: "eq:AA:V-1" }] }, unitScope), true);
assert.equal(orderInScope({ status: "cancelled", plant: "AA", targets: [{ id: "eq:AA:V-1" }] }, unitScope), false);
assert.equal(orderInScope({ status: "approved", plant: "AA", targets: [] }, siteScope), true);

assert.equal(
  alertTouchesScope(
    { plant: "AA", equipment: { id: "eq:AA:A-1" }, tags: [{ id: "tag:AA:T-1" }] },
    unitScope,
  ),
  true,
);
assert.equal(caseTouchesScope({ plant: "AA", equipment: [{ id: "eq:AA:A-2" }] }, unitScope), false);
assert.equal(orderTouchesScope({ plant: "AA", targets: [{ id: "eq:AA:V-1" }] }, unitScope), true);

console.log("attention checks ok");
