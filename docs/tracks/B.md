# Track B: data and analytics

**Owns:** `simulator_service/`, `analytics/`. **Contract owner for:** the data layer (`shared/data/`,
`shared/migrations/`, `shared/schema/timeseries.py`) and new alert or edge types in `shared/schema` that analytics
writes. **LLM budget:** none (no LLM calls in this track).

## Goal

Real analytics for the whole site: alerts with suggested failure modes, few false alarms, and the ammonia makeup
cut seen in the urea plant traced back to its cause.

## Work

1. **Site load.** Load every plant in the pack in one go, with one time shift for the whole site so the plants stay
   aligned (today `writer.load_run` shifts each plant on its own). The urea run is in
   `../ProcessSimulator/UreaSim/runs/demo`. Until track A merges the UREA registry, test with the urea run's
   `tags.csv` and a test-only registry; the real urea analytics land after A's PR.
2. **Operator actions.** The makeup gas rate cut on day 14.5 raises about 13 low-confidence alerts. Cross-check
   alerts against operator events (`TimeSeriesReader.events`): an alert that follows a setpoint or mode change on
   the same or an upstream piece of equipment is labelled as an expected response, not a fault, and doesn't open a
   case. Target: no more than 3 unexplained alerts in the ammonia run outside real faults.
3. **Detectors.** Add data-quality checks (stuck values, spikes, outages) and a control-loop check (e.g. a valve at
   its limit or oscillating). Each writes alerts like the baseline detector. Keep all detectors causal; the
   causality test must cover every detector.
4. **Cross-plant attribution.** Use the pack's `feeds` to follow an alert in one plant upstream: an urea alert whose
   timing matches an ammonia operator event or alert on the feeding equipment gets an edge to it. This is demo
   moment 4. If it needs a new edge type, that is your contract change.
5. **Remaining life:** a basic model (trend extrapolation to a limit) for alerts on degrading equipment, stored on
   the case.
6. **Tuning:** look at every alert in both runs by eye and tune thresholds per tag role or class, never per tag
   name in core code (put any per-tag overrides in the pack, via track A).

## Done when

- One command loads the whole site and runs analytics; tests cover site load, every detector's causality, the
  operator-action check and cross-plant attribution.
- The ammonia cooler-fouling case still opens at about day 26.3; the makeup cut produces an attributed urea alert.
- Note the alert counts per plant (real faults vs unexplained) in the PR.
