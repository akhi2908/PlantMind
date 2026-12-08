"""LLM jobs for the planned records: one body per work order request, work order completion and busy shift log.
The system prompt (rules plus the plant reference) is the same for every job of a plant, so it is cached."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import psycopg

from docgen.events.collect import AlertFact, Equipment
from docgen.events.config import Records
from docgen.events.plan import RecordPlan, ShiftPlan, WorkOrderPlan
from shared.data.clock import run_window
from shared.data.timeseries import TimeSeriesReader


@dataclass
class RecordJob:
    key: str              # also the raw file name
    plant: str
    kind: str             # work_order_request | work_order_report | shift_log
    user: str


def clock(t: datetime, ref: datetime | None = None) -> str:
    """HH:MM, with the day offset from `ref` when it differs (records never carry dates in their text)."""
    s = t.strftime("%H:%M")
    if ref is None:
        return s
    days = (t.date() - ref.date()).days
    return s if days == 0 else f"{s} ({'next day' if days == 1 else f'{days} days later'})"


def plant_context(rec: Records, conn: psycopg.Connection, plant: str) -> str:
    """Equipment by unit, with each tag's description and units (registry from the pack, tags from the store)."""
    reg = rec.pack.registries[plant]
    tags = TimeSeriesReader(conn, as_of=run_window(conn)[1]).tags(plant).set_index("tag")
    name = rec.plant_name(plant)
    lines = [f"## {name} (plant {plant})", ""]
    for u in reg.units:
        lines.append(f"### {u.name}")
        for e in u.equipment:
            lines.append(f"- {e.id} {e.name} ({e.equipment_class}, criticality {e.criticality})")
            for t in e.tags + [t for c in e.components for t in c.tags]:
                if t in tags.index:
                    r = tags.loc[t]
                    lines.append(f"  - `{t}` {r.description} [{r.units}]")
        lines.append("")
    roles = ", ".join(f"{v}" for v in rec.config.roles.values())
    if roles:
        lines.append(f"Roles on site: {roles}; shift crews {', '.join(rec.config.shifts.crews)}.")
    return "\n".join(lines)


def system_blocks(rec: Records, conn: psycopg.Connection, plant: str) -> list[dict]:
    text = rec.prompt("records_system").format(company=rec.company, plant_context=plant_context(rec, conn, plant))
    return [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]


def _eq(e: Equipment) -> str:
    return f"{e.local} {e.name} ({e.equipment_class})"


def _alert_lines(alerts: list[AlertFact], ref: datetime) -> str:
    return "\n".join(f"- {clock(a.time, ref)}: {a.message}" for a in alerts) or "- none"


def _request_user(rec: Records, w: WorkOrderPlan) -> str:
    c = w.case
    rl = c.remaining_life
    rl_text = ""
    if rl and rl.get("hours_left") is not None:
        rl_text = (f"Condition monitoring trend at opening: {rl['tag_id'].split(':')[-1]} moving "
                   f"{rl['rate_per_day']:+.3g} per day, about {rl['hours_left']:.0f} h to its action limit "
                   f"{rl['limit']:.4g}.\n")
    return rec.prompt("work_order_request").format(
        raise_note=f"at {clock(w.raised_at)}", title=w.title, priority=w.priority, craft=w.craft,
        equipment=_eq(w.equipment), case_title=c.title, opened=clock(c.opened), confidence=f"{c.confidence:.2f}",
        failure_mode=c.failure_mode or "none", failure_mode_text=c.failure_mode_text,
        alerts=_alert_lines([a for a in c.alerts if a.time <= w.raised_at], c.opened), remaining_life=rl_text)


OUTCOME = {
    "repair": ("The checks confirmed the suspected condition and it was corrected.",
               "Findings must be consistent with the suspected failure mode on this equipment, with the corrective "
               "work a technician would do for it on site; the readings were back to normal at closure."),
    "no_fault_found": ("No fault found.",
                       "Nothing abnormal was found: every check came back within limits, the alarms had already "
                       "cleared, and the job is closed no fault found with a note to keep monitoring."),
}


def _report_user(rec: Records, w: WorkOrderPlan) -> str:
    c = w.case
    ref = w.raised_at
    events = [(a.time, f"alarm: {a.message}") for a in c.alerts if a.time > w.raised_at]
    events += [(a.cleared, f"alarm cleared: {a.message}") for a in c.alerts if a.cleared and a.cleared <= w.closed_at]
    if c.closed:
        events.append((c.closed, "condition monitoring: readings back to normal, case closed"))
    timeline = "\n".join(f"- {clock(t, ref)}: {txt}" for t, txt in sorted(events)) or "- nothing further"
    request = (f"Investigate suspected {c.failure_mode or 'abnormal readings'} on {w.equipment.local} "
               f"(case opened {clock(c.opened)}); alarms:\n{_alert_lines([a for a in c.alerts if a.time <= w.raised_at], c.opened)}")
    outcome, rule = OUTCOME[w.outcome]
    return rec.prompt("work_order_report").format(
        title=w.title, priority=w.priority, craft=w.craft, equipment=_eq(w.equipment), raised=clock(w.raised_at),
        request=request, timeline=timeline, closed=clock(w.closed_at, ref), hours=f"{w.hours:g}", outcome=outcome,
        outcome_rule=rule)


def shift_entries(s: ShiftPlan) -> list[tuple[datetime, str]]:
    def num(v: float) -> str:
        return f"{v:.4g}"
    out = []
    for a in s.actions:
        what = "mode" if a.role == "MODE" else "setpoint"
        mode = {0.0: "manual", 1.0: "auto"}
        prev, val = ((mode.get(a.previous, num(a.previous)), mode.get(a.value, num(a.value))) if a.role == "MODE"
                     else (f"{num(a.previous)} {a.units}", f"{num(a.value)} {a.units}"))
        out.append((a.time, f"operator action: {a.tag} ({a.description}) {what} {prev} -> {val}"))
    for a in s.alerts:
        note = {"expected_response": " (followed an operator change)",
                "upstream_plant": " (followed an upset in the feeding plant)"}.get(a.explanation or "", "")
        kind = {"data_quality": "instrument/DCS alarm", "control_loop": "control loop alarm"}.get(a.category, "alarm")
        out.append((a.time, f"{kind}: {a.message}{note}"))
    for a in s.cleared:
        out.append((a.cleared, f"cleared: {a.message}"))
    for w in s.raised:
        out.append((w.raised_at, f"work order raised by maintenance on {w.equipment.local} {w.equipment.name} "
                                 f"({w.craft.lower()}, priority {w.priority})"))
    for w in s.closed:
        out.append((w.closed_at, f"work order on {w.equipment.local} {w.equipment.name} closed by maintenance"))
    return sorted(out)


def _shift_user(rec: Records, s: ShiftPlan) -> str:
    name = rec.plant_name(s.plant)
    entries = "\n".join(f"- {clock(t, s.start)}: {txt}" for t, txt in shift_entries(s))
    return rec.prompt("shift_log").format(plant_name=name, shift_name=s.name.lower(), start=clock(s.start),
                                          end=clock(s.end), crew=s.crew, entries=entries)


def jobs(rec: Records, p: RecordPlan) -> list[RecordJob]:
    out = []
    for w in p.work_orders:
        out.append(RecordJob(w.request_key, w.plant, "work_order_request", _request_user(rec, w)))
        if w.closed_at is not None:
            out.append(RecordJob(w.report_key, w.plant, "work_order_report", _report_user(rec, w)))
    for s in p.shifts:
        if not s.quiet:
            out.append(RecordJob(s.key, s.plant, "shift_log", _shift_user(rec, s)))
    return out
