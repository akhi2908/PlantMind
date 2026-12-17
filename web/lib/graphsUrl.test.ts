import assert from "node:assert/strict";
import { parseTagList, parseWindow, writeGraphsParams, MAX_PLOT_TAGS } from "./graphsUrl";

assert.deepEqual(parseTagList("tag:AMM:TI-311, tag:AMM:TI-312"), ["tag:AMM:TI-311", "tag:AMM:TI-312"]);
assert.deepEqual(parseTagList("a,a,b"), ["a", "b"]);
assert.equal(parseTagList("a,b,c,d,e").length, MAX_PLOT_TAGS);

const now = "2026-12-17T18:00:00.000Z";
const start = "2026-12-10T00:00:00.000Z";
assert.deepEqual(parseWindow(new URLSearchParams("hours=24"), now), { kind: "preset", hours: 24 });
assert.deepEqual(parseWindow(new URLSearchParams("all=1"), now), { kind: "all" });
assert.deepEqual(parseWindow(new URLSearchParams(`start=${start}&end=${now}`), now), {
  kind: "custom",
  start,
  end: now,
});

const p = writeGraphsParams({
  tags: ["tag:AMM:TI-311"],
  win: { kind: "preset", hours: 72 },
  alerts: false,
});
assert.equal(p.get("tags"), "tag:AMM:TI-311");
assert.equal(p.get("hours"), "72");
assert.equal(p.get("overlays"), "0");

console.log("graphsUrl.test.ts: ok");
