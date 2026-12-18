import assert from "node:assert/strict";
import { modeForPath } from "./modes";

assert.equal(modeForPath("/"), "now");
assert.equal(modeForPath("/plant"), "now");
assert.equal(modeForPath("/plant?asset=eq:AA:A-1"), "now");

assert.equal(modeForPath("/graphs"), "explore");
assert.equal(modeForPath("/graphs?asset=eq:AA:A-1"), "explore");
assert.equal(modeForPath("/explorer"), "explore");

assert.equal(modeForPath("/alerts"), "work");
assert.equal(modeForPath("/cases"), "work");
assert.equal(modeForPath("/cases/case:CASE-1"), "work");
assert.equal(modeForPath("/work-orders"), "work");
assert.equal(modeForPath("/approvals"), "work");

assert.equal(modeForPath("/documents"), "knowledge");
assert.equal(modeForPath("/documents/doc:MAN@B"), "knowledge");
assert.equal(modeForPath("/graph"), "knowledge");
assert.equal(modeForPath("/graph?node=eq:AA:A-1"), "knowledge");
assert.equal(modeForPath("/analytics"), "knowledge");
assert.equal(modeForPath("/analytics/baseline"), "knowledge");

assert.equal(modeForPath("/agents"), null);
assert.equal(modeForPath("/usage"), null);
assert.notEqual(modeForPath("/graphs"), modeForPath("/graph"));

console.log("modes.test.ts: ok");
