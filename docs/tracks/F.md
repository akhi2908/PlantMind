# Track F: event-driven records and analytics in the pack

**Status:** can start on batch data now; the live backfill path follows part 4.

**Owns:** `docgen/events/` (new), `analytics/` settings plumbing, the pack's new `analytics` section (with the pack
format contract change below). **LLM budget:** $10 cap (suggested; confirm), `docgen` budget key, Message Batches.

## Goal

Work orders and shift logs that follow what happened in the plant, so investigations cite real past records; and
plant-specific analytics behaviour moved out of core code into the pack.

## Work

1. **Event-driven records.** Write work orders and shift logs as events happen, from alerts, cases and operator
   events up to a given time, not from a finished 30-day run. Same generator for the batch run and, later, the live
   backfill and live plant (run it incrementally: only events after the last record). Records go into the graph
   (with provenance, linked to equipment and cases) and into document search. Never read `key/`.
2. **Analytics settings in the pack** (contract change to the pack format, small PR first). An optional
   `analytics:` section in `pack.yaml`, per plant, holding detector settings now in core code: baseline window,
   `z_on`, `z_off`, sustain, clear-after, control-loop and data-quality settings, case threshold and window.
   Today's values are the defaults. Test: a pack can override each value and the override takes effect.
3. **Known operating states** in the same section, so normal plant behaviour stays out of core code. First rule:
   NH3 shipments, `FI-105` above 100 t/h, explain changes on `LI-100` and `FI-105` (never "above 0": FI-105 reads
   about 5 t/h of noise when idle). Part 4 adds recalibration steps and upgrade seams.
4. **"Still in force" rule.** Add a test where a setpoint is changed and left changed, then a real fault develops
   on the same equipment days later; today rule A hides it. Decide and record whether the rule expires after a
   set time (suggested: a pack setting, default 24 h), and make the test pass.

## Done when

- The batch site has work orders and shift logs for every case and operator event, searchable, with the fouling
  case's work order citable by D.
- Every detector setting and the shipment rule come from the pack, with today's alert counts unchanged.
- The still-in-force test passes and the expiry decision is in DECISIONS.md.
