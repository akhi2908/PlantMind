"""Which records the timeline calls for, decided by code (no LLM): times, outcomes, costs, and what each shift log
must mention. Keys are relative to the start of the data (minutes or days), so they stay the same when the same data
is loaded on another day and record bodies can be reused.

- **Work orders**: one per case. Raised `raise_after` the case opened; closed `close_after` the case closed (the
  signal returned to normal). A case that closed within `no_fault_found_shorter_than` is closed "no fault found";
  others are repaired. Without the answer key that is all the records can know: the technician confirms what the
  analytics suspected, or finds nothing.
- **Shift logs**: one per plant per shift that ended by `until`. A shift with operator actions, alerts or work-order
  activity gets an LLM-written handover note; a quiet one gets a short fixed note.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from docgen.events.collect import ActionFact, AlertFact, CaseFact, Equipment, Timeline
from docgen.events.config import RecordsConfig


@dataclass
class WorkOrderPlan:
    key: str                          # e.g. AMM-WO-037440 (minutes from the start of the data to the case opening)
    plant: str
    case: CaseFact
    equipment: Equipment
    raised_at: datetime
    closed_at: datetime | None        # None: still open at `until`
    priority: str
    craft: str
    outcome: str | None = None        # 'repair' | 'no_fault_found' once closed
    hours: float | None = None
    cost: float | None = None

    @property
    def title(self) -> str:
        fm = self.case.failure_mode or "abnormal readings"
        if len(fm) > 1 and fm[1].islower():
            fm = fm[0].lower() + fm[1:]
        return f"{self.equipment.local} {self.equipment.name}: investigate suspected {fm}"

    @property
    def request_key(self) -> str:
        return f"{self.key}-REQ"

    @property
    def report_key(self) -> str:
        return f"{self.key}-CR"


@dataclass
class ShiftPlan:
    key: str                          # e.g. AMM-SL-D014-1 (day 14 from the start of the data, second shift)
    plant: str
    name: str
    crew: str
    start: datetime
    end: datetime
    actions: list[ActionFact] = field(default_factory=list)
    alerts: list[AlertFact] = field(default_factory=list)
    cleared: list[AlertFact] = field(default_factory=list)
    raised: list[WorkOrderPlan] = field(default_factory=list)
    closed: list[WorkOrderPlan] = field(default_factory=list)

    @property
    def quiet(self) -> bool:
        return not (self.actions or self.alerts or self.cleared or self.raised or self.closed)


@dataclass
class RecordPlan:
    timeline: Timeline
    work_orders: list[WorkOrderPlan]
    shifts: list[ShiftPlan]


def _minutes(t: datetime, start: datetime) -> int:
    return int((t - start).total_seconds() // 60)


def plan_work_orders(tl: Timeline, cfg: RecordsConfig) -> list[WorkOrderPlan]:
    w = cfg.work_orders
    out = []
    for c in tl.cases:
        raised = c.opened + w.raise_after
        if raised > tl.until or not c.equipment:
            continue
        eq = c.equipment[0]
        closed = c.closed + w.close_after if c.closed is not None else None
        if closed is not None and closed > tl.until:
            closed = None
        priority = w.priority_by_criticality.get(eq.criticality, "medium")
        if any(a.severity in ("high", "critical") for a in c.alerts) and priority != "critical":
            priority = "high"
        wo = WorkOrderPlan(f"{c.plant}-WO-{_minutes(c.opened, tl.start):06d}", c.plant, c, eq, raised, closed,
                           priority, w.craft(eq.equipment_class))
        if closed is not None:
            wo.outcome = "no_fault_found" if c.closed - c.opened < w.no_fault_found_shorter_than else "repair"
            wo.hours = w.hours[wo.outcome][priority]
            wo.cost = round(wo.hours * w.labour_rate, 2)
        out.append(wo)
    return out


def shift_windows(tl: Timeline, cfg: RecordsConfig) -> list[tuple[int, int, datetime, datetime]]:
    """(day, index in the day, start, end) of every whole shift between the start of the data and `until`. Shift k
    starts at the first shift start of the data's first day plus k shift lengths."""
    s = cfg.shifts
    anchor = tl.start.replace(hour=s.start.hour, minute=s.start.minute, second=0, microsecond=0)
    per_day = round(timedelta(days=1) / s.length)
    k = math.ceil((tl.start - anchor) / s.length)
    out = []
    while anchor + (k + 1) * s.length <= tl.until:
        out.append((k // per_day, k % per_day, anchor + k * s.length, anchor + (k + 1) * s.length))
        k += 1
    return out


def plan_shifts(tl: Timeline, cfg: RecordsConfig, wos: list[WorkOrderPlan]) -> list[ShiftPlan]:
    s = cfg.shifts
    out = []
    for day, idx, start, end in shift_windows(tl, cfg):
        name = s.names[idx % len(s.names)]
        crew = s.crews[(day // 2 + 2 * idx) % len(s.crews)]

        def inside(t):
            return t is not None and start <= t < end
        for plant in tl.plants:
            out.append(ShiftPlan(
                f"{plant}-SL-D{day:03d}-{idx}", plant, name, crew, start, end,
                actions=[a for a in tl.actions if a.plant == plant and inside(a.time)],
                alerts=[a for a in tl.alerts if a.plant == plant and inside(a.time)],
                cleared=[a for a in tl.alerts if a.plant == plant and inside(a.cleared)],
                raised=[w for w in wos if w.plant == plant and inside(w.raised_at)],
                closed=[w for w in wos if w.plant == plant and inside(w.closed_at)]))
    return out


def plan(tl: Timeline, cfg: RecordsConfig) -> RecordPlan:
    wos = plan_work_orders(tl, cfg)
    return RecordPlan(tl, wos, plan_shifts(tl, cfg, wos))
