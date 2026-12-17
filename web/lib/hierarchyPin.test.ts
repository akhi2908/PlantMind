import assert from "node:assert/strict";
import { buildHierarchy } from "./hierarchy";
import { parseStoredPin, scopeForPin, type HierarchyPin } from "./hierarchyPin";
import type { PlantView } from "./types";

assert.equal(parseStoredPin(null), null);
assert.equal(parseStoredPin(""), null);
assert.equal(parseStoredPin("{not-json"), null);
assert.equal(parseStoredPin(JSON.stringify({ id: "", label: "x" })), null);
assert.equal(parseStoredPin(JSON.stringify({ id: "plant:AA", label: 1 })), null);
assert.deepEqual(parseStoredPin(JSON.stringify({ id: "unit:AA:one", label: "Area one" })), {
  id: "unit:AA:one",
  label: "Area one",
});

const view: PlantView = {
  plant_time: "2026-12-17T18:00:00.000Z",
  sites: [{ id: "site:demo", label: "Demo root", location: "Here", plant_ids: ["plant:AA"] }],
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
              components: [],
              tags: [{ id: "tag:AA:T-1", tag: "T-1", description: "T", units: "C", role: "process", series_key: "AA:T-1", range_lo: null, range_hi: null, value: 1, quality: null, time: "2026-12-17T18:00:00.000Z" }],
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
const pin: HierarchyPin = { id: "eq:AA:A-1", label: "Box A1" };

assert.equal(scopeForPin(roots, null), null);
assert.equal(scopeForPin([], pin), null);
assert.equal(scopeForPin(roots, { id: "missing:node", label: "?" }), null);

const scope = scopeForPin(roots, pin);
assert.ok(scope);
assert.equal(scope!.ids.has("eq:AA:A-1"), true);
assert.equal(scope!.ids.has("tag:AA:T-1"), true);
const plantScope = scopeForPin(roots, { id: "plant:AA", label: "Line A" });
assert.ok(plantScope?.plants.has("AA"));

assert.equal(scopeForPin(roots, { id: pin.id, label: "stale label" })!.ids.size, scope!.ids.size);

console.log("hierarchyPin.test.ts: ok");