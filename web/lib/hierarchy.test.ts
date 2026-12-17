import assert from "node:assert/strict";
import {
  alertTouchesScope,
  buildHierarchy,
  caseTouchesScope,
  docHitTouchesScope,
  documentTouchesScope,
  findNode,
  orderTouchesScope,
  proposalTouchesScope,
  workScope,
  type WorkScope,
} from "./hierarchy";
import type { PlantView } from "./types";

const NOW = "2026-12-17T18:00:00.000Z";

const view: PlantView = {
  plant_time: NOW,
  sites: [{ id: "site:demo", label: "Demo root", location: "Here", plant_ids: ["plant:AA", "plant:BB"] }],
  plants: [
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
              tags: [{ id: "tag:AA:T-1", tag: "T-1", description: "Loop temp", units: "C", role: "process", series_key: "AA:T-1", range_lo: 0, range_hi: 100, value: 50, quality: null, time: NOW }],
              alerts: [],
              status: "fault",
            },
            {
              id: "eq:AA:V-1",
              label: "Box V1",
              equipment_class: "control_valve",
              criticality: "high",
              components: [],
              tags: [{ id: "tag:AA:T-2", tag: "T-2", description: "Vibration", units: "mm/s", role: "process", series_key: "AA:T-2", range_lo: 0, range_hi: 8, value: 6, quality: null, time: NOW }],
              alerts: [],
              status: "control_loop",
            },
          ],
        },
      ],
    },
    {
      id: "plant:BB",
      code: "BB",
      label: "Line B",
      units: [
        {
          id: "unit:BB:one",
          label: "Area beta",
          equipment: [
            {
              id: "eq:BB:B-1",
              label: "Box B1",
              equipment_class: "vessel",
              criticality: "high",
              components: [],
              tags: [],
              alerts: [],
              status: "upstream",
            },
          ],
        },
      ],
    },
  ],
};

const roots = buildHierarchy(view);
const boxA1Scope = workScope(findNode(roots, "eq:AA:A-1")!);
const areaOneScope = workScope(findNode(roots, "unit:AA:one")!);
const lineAScope = workScope(findNode(roots, "plant:AA")!);
const siteScope = workScope(roots[0]);

function scopeIds(scope: WorkScope): string[] {
  return [...scope.ids].sort();
}

assert.deepEqual(scopeIds(boxA1Scope), ["comp:AA:A-1/part", "eq:AA:A-1", "tag:AA:T-1"].sort());
assert.equal(areaOneScope.ids.has("eq:AA:A-1"), true);
assert.equal(areaOneScope.ids.has("eq:BB:B-1"), false);

assert.equal(caseTouchesScope({ plant: "AA", equipment: [{ id: "eq:AA:A-1" }] }, boxA1Scope), true);
assert.equal(caseTouchesScope({ plant: "AA", equipment: [{ id: "eq:AA:V-1" }] }, boxA1Scope), false);
assert.equal(caseTouchesScope({ plant: "AA", equipment: [] }, lineAScope), true);
assert.equal(caseTouchesScope({ plant: "BB", equipment: [] }, lineAScope), false);

assert.equal(orderTouchesScope({ plant: "AA", targets: [{ id: "tag:AA:T-1" }] }, boxA1Scope), true);
assert.equal(orderTouchesScope({ plant: "AA", targets: [{ id: "eq:BB:B-1" }] }, areaOneScope), false);
assert.equal(orderTouchesScope({ plant: null, targets: [] }, siteScope), false);

assert.equal(
  alertTouchesScope(
    {
      plant: "AA",
      equipment: { id: "eq:AA:A-1" },
      tags: [{ id: "tag:AA:T-1" }],
    },
    boxA1Scope,
  ),
  true,
);
assert.equal(
  alertTouchesScope(
    { plant: "AA", equipment: null, tags: [{ id: "tag:AA:T-2" }] },
    boxA1Scope,
  ),
  false,
);
assert.equal(
  alertTouchesScope({ plant: "AA", equipment: null, tags: [] }, lineAScope),
  true,
);
assert.equal(
  alertTouchesScope({ plant: "BB", equipment: null, tags: [] }, lineAScope),
  false,
);

assert.equal(
  proposalTouchesScope(
    { plant: "AA", payload: { equipment_id: "eq:AA:V-1" } },
    areaOneScope,
  ),
  true,
);
assert.equal(
  proposalTouchesScope({ plant: "AA", payload: { tag_id: "tag:BB:X-1" } }, areaOneScope),
  false,
);
assert.equal(proposalTouchesScope({ plant: "AA", payload: {} }, lineAScope), true);

assert.equal(
  documentTouchesScope(
    { plant: "AA", describes: [{ id: "comp:AA:A-1/part" }] },
    boxA1Scope,
  ),
  true,
);
assert.equal(documentTouchesScope({ plant: "AA", describes: [] }, lineAScope), true);
assert.equal(documentTouchesScope({ plant: "BB", describes: [] }, lineAScope), false);

assert.equal(docHitTouchesScope({ node_ids: ["tag:AA:T-1", "doc:chunk:1"] }, boxA1Scope), true);
assert.equal(docHitTouchesScope({ node_ids: ["eq:BB:B-1"] }, boxA1Scope), false);

console.log("hierarchy.test.ts: ok");