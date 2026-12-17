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
  sites: [{ id: "site:GULF", label: "Gulf", location: "TX", plant_ids: ["plant:AMM", "plant:URE"] }],
  plants: [
    {
      id: "plant:AMM",
      code: "AMM",
      label: "Ammonia",
      units: [
        {
          id: "unit:AMM:syn",
          label: "Synthesis",
          equipment: [
            {
              id: "equipment:AMM:R-101",
              label: "Converter R-101",
              equipment_class: "reactor",
              criticality: "high",
              components: [{ id: "component:AMM:bed", label: "Catalyst bed" }],
              tags: [{ id: "tag:AMM:TI-101", tag: "TI-101", description: "Outlet temp", units: "C", role: "process", series_key: "AMM.TI-101", range_lo: 400, range_hi: 520, value: 508, quality: null, time: NOW }],
              alerts: [],
              status: "fault",
            },
            {
              id: "equipment:AMM:C-201",
              label: "Compressor C-201",
              equipment_class: "compressor",
              criticality: "high",
              components: [],
              tags: [{ id: "tag:AMM:VI-201", tag: "VI-201", description: "Vibration", units: "mm/s", role: "process", series_key: "AMM.VI-201", range_lo: 0, range_hi: 8, value: 6, quality: null, time: NOW }],
              alerts: [],
              status: "control_loop",
            },
          ],
        },
      ],
    },
    {
      id: "plant:URE",
      code: "URE",
      label: "Urea",
      units: [
        {
          id: "unit:URE:syn",
          label: "Synthesis",
          equipment: [
            {
              id: "equipment:URE:R-501",
              label: "Reactor R-501",
              equipment_class: "reactor",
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
const r101Scope = workScope(findNode(roots, "equipment:AMM:R-101")!);
const synthScope = workScope(findNode(roots, "unit:AMM:syn")!);
const ammPlantScope = workScope(findNode(roots, "plant:AMM")!);
const siteScope = workScope(roots[0]);

function scopeIds(scope: WorkScope): string[] {
  return [...scope.ids].sort();
}

assert.deepEqual(scopeIds(r101Scope), ["component:AMM:bed", "equipment:AMM:R-101", "tag:AMM:TI-101"].sort());
assert.equal(synthScope.ids.has("equipment:AMM:R-101"), true);
assert.equal(synthScope.ids.has("equipment:URE:R-501"), false);

assert.equal(caseTouchesScope({ plant: "AMM", equipment: [{ id: "equipment:AMM:R-101" }] }, r101Scope), true);
assert.equal(caseTouchesScope({ plant: "AMM", equipment: [{ id: "equipment:AMM:C-201" }] }, r101Scope), false);
assert.equal(caseTouchesScope({ plant: "AMM", equipment: [] }, ammPlantScope), true);
assert.equal(caseTouchesScope({ plant: "URE", equipment: [] }, ammPlantScope), false);

assert.equal(orderTouchesScope({ plant: "AMM", targets: [{ id: "tag:AMM:TI-101" }] }, r101Scope), true);
assert.equal(orderTouchesScope({ plant: "AMM", targets: [{ id: "equipment:URE:R-501" }] }, synthScope), false);
assert.equal(orderTouchesScope({ plant: null, targets: [] }, siteScope), false);

assert.equal(
  alertTouchesScope(
    {
      plant: "AMM",
      equipment: { id: "equipment:AMM:R-101" },
      tags: [{ id: "tag:AMM:TI-101" }],
    },
    r101Scope,
  ),
  true,
);
assert.equal(
  alertTouchesScope(
    { plant: "AMM", equipment: null, tags: [{ id: "tag:AMM:VI-201" }] },
    r101Scope,
  ),
  false,
);
assert.equal(
  alertTouchesScope({ plant: "AMM", equipment: null, tags: [] }, ammPlantScope),
  true,
);
assert.equal(
  alertTouchesScope({ plant: "URE", equipment: null, tags: [] }, ammPlantScope),
  false,
);

assert.equal(
  proposalTouchesScope(
    { plant: "AMM", payload: { equipment_id: "equipment:AMM:C-201" } },
    synthScope,
  ),
  true,
);
assert.equal(
  proposalTouchesScope({ plant: "AMM", payload: { tag_id: "tag:URE:FI-501" } }, synthScope),
  false,
);
assert.equal(proposalTouchesScope({ plant: "AMM", payload: {} }, ammPlantScope), true);

assert.equal(
  documentTouchesScope(
    { plant: "AMM", describes: [{ id: "component:AMM:bed" }] },
    r101Scope,
  ),
  true,
);
assert.equal(documentTouchesScope({ plant: "AMM", describes: [] }, ammPlantScope), true);
assert.equal(documentTouchesScope({ plant: "URE", describes: [] }, ammPlantScope), false);

assert.equal(docHitTouchesScope({ node_ids: ["tag:AMM:TI-101", "doc:chunk:1"] }, r101Scope), true);
assert.equal(docHitTouchesScope({ node_ids: ["equipment:URE:R-501"] }, r101Scope), false);

console.log("hierarchy.test.ts: ok");