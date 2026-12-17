"""Shared contract #5 (part): agent tool signatures. Inputs and outputs are Pydantic models, so the same
schemas can back an MCP wrapper later. Every tool runs inside a session: it sees only what that session's
clock and scope allow.

Track D owns this contract. Read tools: tag history, subgraph, alerts, documents, procedures, work orders, shift
logs, proposals. Write tools: open a case (no approval) and propose a work order, setpoint or schedule change (a
human approves it through `agents/approvals.py`).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from knowledge.search import DocumentHit
from shared.schema.nodes import ProposalKind, Severity


class _M(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---------- get_tag_history ----------

class TagHistoryInput(_M):
    tag_id: str = Field(description="Tag node id, e.g. tag:<PLANT>:<TAG>")
    hours_back: float = Field(default=24, gt=0, le=24 * 60, description="Window ending at the plant clock")
    start: datetime | None = Field(default=None, description="Explicit window start. When set, hours_back is ignored.")
    end: datetime | None = Field(default=None, description="Explicit window end, never after the plant clock.")
    resample_minutes: int = Field(default=30, ge=1, le=24 * 60)


class TagHistoryOutput(_M):
    tag_id: str
    description: str
    units: str
    plant_time: datetime
    points: list[tuple[datetime, float]] = Field(description="Mean of good values per interval, oldest first")
    first: float | None
    last: float | None
    minimum: float | None
    maximum: float | None
    baseline_hint: str = Field(description="How the last value compares with the start of the window")


# ---------- get_subgraph ----------

class SubgraphInput(_M):
    node_id: str
    depth: int = Field(default=1, ge=1, le=3)
    node_types: list[str] | None = Field(default=None, description="Only include these node types")


class SubgraphOutput(_M):
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]


# ---------- find_alerts ----------

class FindAlertsInput(_M):
    equipment_id: str | None = Field(default=None, description="Only alerts raised for this equipment")
    plant: str | None = Field(default=None, description="Only alerts in this plant, by code, e.g. <PLANT>")
    hours_back: float = Field(default=72, gt=0, le=24 * 60)
    limit: int = Field(default=20, ge=1, le=100)


class ExplainedBy(_M):
    """What explains an alert (an `explained_by` edge): the setpoint or mode tag of an operator change, or an
    earlier alert it follows from, e.g. in a feeding plant."""
    target_id: str = Field(description="Tag id (operator change) or alert id (upstream alert)")
    kind: str = Field(description="operator_action | upstream_alert")
    lag_minutes: float | None = Field(description="Minutes from the explaining event to this alert")
    event_time: datetime | None = None
    previous: float | None = Field(default=None, description="Operator actions: value before the change")
    value: float | None = Field(default=None, description="Operator actions: value after the change")


class AlertSummary(_M):
    alert_id: str
    time: datetime
    severity: str
    message: str
    equipment_id: str | None
    tags: list[dict[str, Any]] = Field(description="Tags it fired on, with direction")
    suggested_failure_modes: list[dict[str, Any]] = Field(description="Failure mode id, name, confidence")
    case_id: str | None
    cleared_at: datetime | None
    confidence: float
    category: str = Field(description="process | data_quality | control_loop")
    explanation: str | None = Field(
        description="expected_response (follows an operator change), upstream_plant (follows an event in a "
                    "feeding plant), or None: unexplained, a possible fault here")
    explained_by: list[ExplainedBy] = Field(default_factory=list)


class FindAlertsOutput(_M):
    plant_time: datetime
    alerts: list[AlertSummary]


# ---------- search_documents ----------

class SearchDocumentsInput(_M):
    query: str = Field(min_length=2, description="What to look for, in plain words")
    node_ids: list[str] | None = Field(
        default=None, description="Only chunks about these nodes (equipment, unit, tag ids). Pass the equipment you "
                                  "investigate, so another plant's documents don't crowd the results")
    doc_types: list[str] | None = Field(default=None, description="e.g. manual, sop, pid, business_data, shift_log")
    include_superseded: bool = Field(default=True, description="Superseded revisions are flagged by status")
    k: int = Field(default=5, ge=1, le=15)


class SearchDocumentsOutput(_M):
    hits: list[DocumentHit] = Field(description="Best chunks first; cite doc_id and section")


# ---------- get_procedure ----------

class GetProcedureInput(_M):
    task: str = Field(min_length=2, description="The task, e.g. 'reduce feed rate' or 'start up after a trip'")
    node_id: str | None = Field(default=None, description="Equipment or unit the task is on")


class ProcedureSection(_M):
    doc_id: str
    title: str
    revision: str | None
    status: str
    section: str
    text: str = Field(description="The whole section, in order")


class GetProcedureOutput(_M):
    sections: list[ProcedureSection] = Field(description="Best matching procedure sections first")


# ---------- find_work_orders ----------

class FindWorkOrdersInput(_M):
    equipment_id: str | None = Field(default=None, description="Work orders on this equipment (or its components)")
    case_id: str | None = Field(default=None, description="Work orders spawned by this case")
    status: str | None = Field(default=None, description="approved | in_progress | closed | cancelled")
    days_back: float = Field(default=3650, gt=0, description="Opened within this many days before the plant clock")
    limit: int = Field(default=20, ge=1, le=100)


class WorkOrderSummary(_M):
    work_order_id: str
    opened: datetime
    title: str
    status: str
    priority: str
    description: str | None
    finding: str | None = Field(description="What the technician found")
    cost: float | None
    closed_at: datetime | None
    targets: list[str] = Field(description="Equipment or component ids")
    case_id: str | None
    found_failure_modes: list[str]
    parts_used: list[dict[str, Any]]
    source: str = Field(description="Who wrote it: human, agent, analytic")


class FindWorkOrdersOutput(_M):
    plant_time: datetime
    work_orders: list[WorkOrderSummary]


# ---------- find_shift_logs ----------

class FindShiftLogsInput(_M):
    plant: str | None = Field(default=None, description="Plant code")
    hours_back: float = Field(default=72, gt=0, le=24 * 400)
    node_id: str | None = Field(default=None, description="Only entries that mention this equipment or tag")
    limit: int = Field(default=10, ge=1, le=50)


class ShiftLogEntry(_M):
    doc_id: str
    time: datetime | None
    title: str
    text: str


class FindShiftLogsOutput(_M):
    plant_time: datetime
    entries: list[ShiftLogEntry] = Field(description="Newest first")


# ---------- open_case (no approval) ----------

class OpenCaseInput(_M):
    title: str = Field(min_length=5)
    summary: str = Field(min_length=10, description="What the evidence shows, with the ids it rests on")
    equipment_id: str
    failure_mode_ids: list[str] = Field(default_factory=list, description="Suspected failure modes")
    alert_ids: list[str] = Field(default_factory=list, description="Alerts that are evidence for it")
    confidence: float = Field(ge=0, le=1)


class OpenCaseOutput(_M):
    case_id: str
    plant_time: datetime


# ---------- proposals (need human approval) ----------

class ProposeWorkOrderInput(_M):
    title: str = Field(min_length=5)
    reason: str = Field(min_length=10, description="Why, citing the evidence ids")
    equipment_id: str = Field(description="Equipment or component the work is on")
    description: str | None = Field(default=None, description="Scope of work")
    priority: Severity = Severity.MEDIUM
    estimated_cost: float | None = Field(default=None, ge=0, description="In the plant's currency")
    case_id: str | None = None


class ProposeSetpointChangeInput(_M):
    tag_id: str = Field(description="The setpoint, mode or output tag id, e.g. tag:<PLANT>:<LOOP>.SP")
    value: float = Field(description="New value, in the tag's units (a mode: 0 manual, 1 auto)")
    reason: str = Field(min_length=10, description="Why, and the expected effect, citing the evidence ids")
    estimated_cost: float | None = Field(default=None, description="Cost (negative = saving) per day, if known")
    case_id: str | None = None


class ProposeScheduleChangeInput(_M):
    title: str = Field(min_length=5)
    reason: str = Field(min_length=10)
    change: dict[str, Any] = Field(description="What to move and to when, e.g. {'item': ..., 'from': ..., 'to': ...}")
    estimated_cost: float | None = None
    case_id: str | None = None


class ProposalSummary(_M):
    proposal_id: str
    kind: ProposalKind
    title: str
    reason: str
    status: str = Field(description="pending | approved | rejected | expired | applied")
    payload: dict[str, Any]
    estimated_cost: float | None
    requested_by: str | None
    created: datetime
    expires_at: datetime | None
    decided_by: str | None
    decided_at: datetime | None
    case_id: str | None
    work_order_id: str | None = Field(description="Work order created on approval")
    applied_at: datetime | None = Field(default=None, description="When the plant applied the change (live plant)")
    plant_note: str | None = Field(default=None, description="What happened to an approved change at the plant")


class FindProposalsInput(_M):
    status: str | None = Field(default=None, description="pending | approved | rejected | expired | applied")
    limit: int = Field(default=20, ge=1, le=100)


class FindProposalsOutput(_M):
    plant_time: datetime
    proposals: list[ProposalSummary]
