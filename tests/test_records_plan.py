"""Event-driven records, planning and prompts on a synthetic timeline (no database, no LLM)."""
import re
from datetime import datetime, timedelta, timezone

from docgen.events.collect import ActionFact, AlertFact, CaseFact, Equipment, Timeline
from docgen.events.config import Records
from docgen.events.plan import plan
from docgen.events.prompts import jobs
from shared.packs import load_pack

from .conftest import PACK

T0 = datetime(2026, 3, 1, tzinfo=timezone.utc)
EQ = Equipment("eq:P:E-1", "P", "E-1", "Cooler", "heat_exchanger", "high")
H = timedelta(hours=1)


def _alert(i, h, cleared_h=None, case=None):
    return AlertFact(f"alert:ALR-{i:06d}", "P", T0 + h * H, T0 + cleared_h * H if cleared_h else None,
                     f"Abnormal readings on Cooler: TI-{i}", "process", "medium", None, [EQ], case)


def timeline(until_h: float) -> Timeline:
    """Two cases: a long one (day 2 to day 4) and a short one (6 h, day 6); one operator action on day 3."""
    until = T0 + until_h * H
    cap = lambda t: t if t is not None and t <= until else None          # what the graph view would show
    long_alerts = [_alert(1, 48, 96, "case:CASE-000001"), _alert(2, 50, 95, "case:CASE-000001")]
    short_alerts = [_alert(3, 144, 150, "case:CASE-000002")]
    alerts = [a for a in long_alerts + short_alerts if a.time <= until]
    for a in alerts:
        a.cleared = cap(a.cleared)
    cases = [CaseFact("case:CASE-000001", "P", T0 + 48 * H, cap(T0 + 96 * H), "Suspected fouling", "Fouling",
                      "fm:P:fouling", "Fouling text", 0.8, [EQ], [a for a in alerts if a.case_id == "case:CASE-000001"]),
             CaseFact("case:CASE-000002", "P", T0 + 144 * H, cap(T0 + 150 * H), "Suspected fouling", "Fouling",
                      "fm:P:fouling", "Fouling text", 0.6, [EQ], [a for a in alerts if a.case_id == "case:CASE-000002"])]
    actions = [ActionFact("P", T0 + 75 * H, "FIC-1.SP", "Feed flow setpoint", "t/h", "SP", 70.0, 66.0, EQ)]
    return Timeline(T0, until, ["P"], [c for c in cases if c.opened <= until], alerts,
                    [a for a in actions if a.time <= until])


def cfg():
    return Records(load_pack(PACK)).config


def test_work_orders_follow_cases():
    rp = plan(timeline(10 * 24), cfg())
    long, short = rp.work_orders
    w = cfg().work_orders
    assert long.raised_at == T0 + 48 * H + w.raise_after
    assert long.closed_at == T0 + 96 * H + w.close_after and long.outcome == "repair"
    assert short.outcome == "no_fault_found"                      # closed within 12 h
    assert long.cost == long.hours * w.labour_rate and long.priority == "high"
    assert long.key == "P-WO-002880" and short.key == "P-WO-008640"   # minutes from the start of the data


def test_records_never_know_the_future():
    """Planned as of day 3, the long case is still open: no closure, no report job, no cleared alarm."""
    rp = plan(timeline(72), cfg())
    (wo,) = rp.work_orders
    assert wo.closed_at is None and wo.outcome is None
    keys = {j.key for j in jobs(Records(load_pack(PACK)), rp)}
    assert wo.request_key in keys and wo.report_key not in keys
    assert all(s.end <= T0 + 72 * H for s in rp.shifts)


def test_plans_are_stable_as_time_moves_on():
    """Running again later only adds records: earlier keys and contents stay the same (incremental generation)."""
    early, late = plan(timeline(72), cfg()), plan(timeline(10 * 24), cfg())
    assert {s.key for s in early.shifts} <= {s.key for s in late.shifts}
    late_by_key = {s.key: s for s in late.shifts}
    for s in early.shifts:
        assert (len(s.actions), len(s.alerts), len(s.raised)) == (len(late_by_key[s.key].actions),
                                                                   len(late_by_key[s.key].alerts),
                                                                   len(late_by_key[s.key].raised))
    assert early.work_orders[0].key == late.work_orders[0].key


def test_shifts_cover_every_event_once():
    rp = plan(timeline(10 * 24), cfg())
    s = cfg().shifts
    assert all(x.end - x.start == s.length for x in rp.shifts)
    starts = [x.start for x in rp.shifts]
    assert starts == sorted(starts) and all(b - a == s.length for a, b in zip(starts, starts[1:]))
    assert starts[0].hour == s.start.hour and starts[0] >= T0
    tl = rp.timeline
    assert sum(len(x.actions) for x in rp.shifts) == len(tl.actions)
    in_shifts = [a for a in tl.alerts if starts[0] <= a.time < rp.shifts[-1].end]
    assert sum(len(x.alerts) for x in rp.shifts) == len(in_shifts)
    busy = [x for x in rp.shifts if not x.quiet]
    assert any(x.actions for x in busy) and any(x.raised for x in busy) and any(x.closed for x in busy)


def test_prompts_carry_facts_but_no_dates():
    rec = Records(load_pack(PACK))
    rp = plan(timeline(10 * 24), cfg())
    js = jobs(rec, rp)
    assert {j.kind for j in js} == {"work_order_request", "work_order_report", "shift_log"}
    for j in js:
        assert not re.search(r"\d{4}-\d{2}-\d{2}", j.user), j.key
    log = next(j for j in js if j.kind == "shift_log" and "FIC-1.SP" in j.user)
    assert "70 t/h -> 66 t/h" in log.user
    nff = next(j for j in js if j.key == rp.work_orders[1].report_key)
    assert "no fault found" in nff.user.lower()
