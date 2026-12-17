import assert from "node:assert/strict";
import { buildHierarchy } from "./hierarchy";
import { parseStoredPin, scopeForPin, type HierarchyPin } from "./hierarchyPin";
import type { PlantView } from "./types";

assert.equal(parseStoredPin(null), null);
assert.equal(parseStoredPin(""), null);
assert.equal(parseStoredPin("{not-json"), null);
assert.equal(parseStoredPin(JSON.stringify({ id: "", label: "x" })), null);
assert.equal(parseStoredPin(JSON.stringify({ id: "plant:AMM", label: 1 })), null);
assert.deepEqual(parseStoredPin(JSON.stringify({ id: "unit:AMM:syn", label: "Synthesis" })), {
  id: "unit:AMM:syn",
  label: "Synthesis",
});

const view: PlantView = {
  plant_time: "2026-12-17T18:00:00.000Z",
  sites: [{ id: "site:GULF", label: "Gulf", location: "TX", plant_ids: ["plant:AMM"] }],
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
              components: [],
              tags: [{ id: "tag:AMM:TI-101", tag: "TI-101", description: "T", units: "C", role: "process", series_key: "AMM.TI-101", range_lo: null, range_hi: null, value: 1, quality: null, time: "2026-12-17T18:00:00.000Z" }],
              alerts: [],
              status: "ok",
            },
          ],
        },
      ],
    },
  ],
};

const roots = buildHierarchy(view);
const pin: HierarchyPin = { id: "equipment:AMM:R-101", label: "Converter R-101" };

assert.equal(scopeForPin(roots, null), null);
assert.equal(scopeForPin([], pin), null);
assert.equal(scopeForPin(roots, { id: "missing:node", label: "?" }), null);

const scope = scopeForPin(roots, pin);
assert.ok(scope);
assert.equal(scope!.ids.has("equipment:AMM:R-101"), true);
assert.equal(scope!.ids.has("tag:AMM:TI-101"), true);
const plantScope = scopeForPin(roots, { id: "plant:AMM", label: "Ammonia" });
assert.ok(plantScope?.plants.has("AMM"));

assert.equal(scopeForPin(roots, { id: pin.id, label: "stale label" })!.ids.size, scope!.ids.size);

console.log("hierarchyPin.test.ts: ok");