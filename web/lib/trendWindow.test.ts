import assert from "node:assert/strict";
import { alertOverlaps, fromUtcInput, hoursBack, resampleMinutes, spanHours, toUtcInput, trendPath } from "./trendWindow";

assert.equal(resampleMinutes(6), 10);
assert.equal(resampleMinutes(72), 10);
assert.equal(resampleMinutes(24 * 8), 60);
assert.equal(resampleMinutes(24 * 40), 120);

const end = "2026-12-17T12:00:00.000Z";
assert.equal(hoursBack(end, 6), "2026-12-17T06:00:00.000Z");
assert.equal(toUtcInput(end), "2026-12-17T12:00");
assert.equal(fromUtcInput("2026-12-15T08:30"), "2026-12-15T08:30:00.000Z");
assert.equal(spanHours("2026-12-15T00:00:00.000Z", "2026-12-17T00:00:00.000Z"), 48);

const path = trendPath("tag:AA:T-1", { start: "2026-10-01T00:00:00.000Z", end: "2026-12-17T00:00:00.000Z" });
assert.ok(path.includes("start="));
assert.ok(path.includes("resample_minutes=120"));
assert.ok(!path.includes("hours="));
assert.equal(trendPath("tag:AA:T-1", { hours: 72 }), "/trend?tag_id=tag%3AAA%3AT-1&hours=72&resample_minutes=10");

const startMs = Date.parse("2026-12-16T00:00:00.000Z");
const endMs = Date.parse("2026-12-17T00:00:00.000Z");
assert.equal(alertOverlaps("2026-12-16T06:00:00.000Z", "2026-12-16T08:00:00.000Z", startMs, endMs), true);
assert.equal(alertOverlaps("2026-12-10T06:00:00.000Z", "2026-12-10T08:00:00.000Z", startMs, endMs), false);
assert.equal(alertOverlaps("2026-12-15T06:00:00.000Z", null, startMs, endMs), true);

console.log("trend window checks ok");
