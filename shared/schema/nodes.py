"""Graph node models. Generic concepts only: no process names belong here.

A node is `Node(id, type, props, provenance, session_id, event_time)`. `props` is validated against the
props model of its type (`PROPS_MODEL`). Pack-specific extras go in `attributes`.

- `event_time` is plant time (the demo clock), required for records that happen at a moment (alerts, cases,
  work orders, proposals) and optional for documents. The read API hides nodes whose event_time is after the
  session's clock. Static nodes (assets, failure modes) have none.
- `session_id` marks records private to one user session (contracts-v2). Plant records written by agents or users
  (cases, work orders, proposals) are shared by default (no session_id), like analytics output; one may carry a
  session_id when it belongs to one visitor's conversation. Records written by anything else never carry one.
"""
from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from shared.provenance import Provenance, Source
from shared.schema.ids import NodeType, parse_id


class _Props(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attributes: dict[str, Any] = Field(default_factory=dict, description="Pack-specific extras")


class Criticality(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TagRole(StrEnum):
    PV = "PV"
    SP = "SP"
    OP = "OP"
    MODE = "MODE"
    IND = "IND"


class SiteProps(_Props):
    name: str
    location: str | None = None


class PlantProps(_Props):
    name: str
    code: str


class UnitProps(_Props):
    name: str
    function: str | None = None


class EquipmentProps(_Props):
    name: str
    equipment_class: str = Field(description="Code from shared/standard/equipment_classes.yaml")
    criticality: Criticality = Criticality.MEDIUM
    install_date: date | None = None


class ComponentProps(_Props):
    name: str
    component_type: str


class TagProps(_Props):
    description: str
    units: str
    range_lo: float | None = None
    range_hi: float | None = None
    role: TagRole
    instrument_class: str | None = None
    loop: str | None = None
    dcs_node: str | None = None
    series_key: str = Field(description="Key in the time-series store, e.g. 'AMM:PI-501'")


class FailureModeProps(_Props):
    name: str
    description: str
    severity: Severity = Severity.MEDIUM
    equipment_classes: list[str] = Field(default_factory=list, description="Classes it applies to (generic)")
    symptoms: list[str] = Field(default_factory=list)
    typical_causes: list[str] = Field(default_factory=list)


class DocStatus(StrEnum):
    CURRENT = "current"
    SUPERSEDED = "superseded"


class DocumentProps(_Props):
    """One revision of a document (`doc:[<plant>:]<number>@<rev>`). Its text lives in `chunks`, linked by doc_id;
    `describes` edges point at the assets it covers and `supersedes` at the revision it replaces."""
    doc_type: str = Field(description="e.g. manual, sop, pid, business_data, inspection_report, shift_log")
    title: str
    revision: str | None = None
    doc_date: date | None = None
    author: str | None = None
    status: DocStatus = DocStatus.CURRENT
    uri: str | None = Field(default=None, description="Source file, relative to the repo root, e.g. for citations")


class AlertCategory(StrEnum):
    PROCESS = "process"              # the process deviates from normal
    DATA_QUALITY = "data_quality"    # the measurement is bad (outage, stuck value, spikes), not the process
    CONTROL_LOOP = "control_loop"    # a control loop misbehaves (valve at its limit, oscillation)


class AlertExplanation(StrEnum):
    EXPECTED_RESPONSE = "expected_response"   # follows an operator setpoint or mode change; not a fault
    UPSTREAM_PLANT = "upstream_plant"         # follows an event or alert in a feeding plant


class AlertProps(_Props):
    severity: Severity
    detector: str
    message: str
    cleared_at: datetime | None = Field(default=None, description="Plant time the condition returned to normal")
    category: AlertCategory = AlertCategory.PROCESS
    explanation: AlertExplanation | None = Field(
        default=None, description="Why this is not a fault here; None = unexplained. See `explained_by` edges")


class RemainingLife(BaseModel):
    """Trend extrapolation of a degrading tag to a limit, made at `estimated_at` (plant time) from past data."""
    model_config = ConfigDict(extra="forbid")

    tag_id: str
    limit: float = Field(description="Value at which the equipment needs action, in the tag's units")
    estimated_at: datetime
    reaches_limit_at: datetime | None = Field(description="Predicted plant time; None if not trending towards it")
    hours_left: float | None = None
    rate_per_day: float = Field(description="Fitted trend, tag units per day")
    method: str


class CaseStatus(StrEnum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    CLOSED = "closed"


class CaseProps(_Props):
    title: str
    status: CaseStatus = CaseStatus.OPEN
    summary: str | None = None
    closed_at: datetime | None = None
    remaining_life: RemainingLife | None = None


class WorkOrderStatus(StrEnum):
    APPROVED = "approved"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class WorkOrderProps(_Props):
    title: str
    status: WorkOrderStatus = WorkOrderStatus.APPROVED
    priority: Severity = Severity.MEDIUM
    description: str | None = None
    finding: str | None = Field(default=None, description="What the technician found, free text")
    cost: float | None = None
    closed_at: datetime | None = None


class ProposalKind(StrEnum):
    WORK_ORDER = "work_order"
    SETPOINT_CHANGE = "setpoint_change"
    SCHEDULE_CHANGE = "schedule_change"


class ProposalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"        # nobody decided before expires_at
    APPLIED = "applied"        # an approved change was sent to the plant (live mode)


class ProposalProps(_Props):
    kind: ProposalKind
    title: str
    reason: str
    status: ProposalStatus = ProposalStatus.PENDING
    payload: dict[str, Any] = Field(default_factory=dict, description="e.g. {'tag': ..., 'value': ...}")
    estimated_cost: float | None = None
    requested_by: str | None = Field(default=None, description="Agent or user who asked for it, e.g. user:<id>")
    decided_by: str | None = Field(default=None, description="Approver (or rejecter): a user with the approver role")
    decided_at: datetime | None = None
    expires_at: datetime | None = Field(default=None, description="Plant time after which a pending proposal expires")
    applied_at: datetime | None = None


class SparePartProps(_Props):
    name: str
    stock: int = 0
    lead_time_days: int | None = None
    unit_cost: float | None = None


class RoleProps(_Props):
    name: str
    shift: str | None = None


PROPS_MODEL: dict[NodeType, type[_Props]] = {
    NodeType.SITE: SiteProps, NodeType.PLANT: PlantProps, NodeType.UNIT: UnitProps,
    NodeType.EQUIPMENT: EquipmentProps, NodeType.COMPONENT: ComponentProps, NodeType.TAG: TagProps,
    NodeType.FAILURE_MODE: FailureModeProps, NodeType.DOCUMENT: DocumentProps, NodeType.ALERT: AlertProps,
    NodeType.CASE: CaseProps, NodeType.WORK_ORDER: WorkOrderProps, NodeType.PROPOSAL: ProposalProps,
    NodeType.SPARE_PART: SparePartProps, NodeType.ROLE: RoleProps,
}

EVENT_TIME_REQUIRED = {NodeType.ALERT, NodeType.CASE, NodeType.WORK_ORDER, NodeType.PROPOSAL}
EVENT_TIME_ALLOWED = EVENT_TIME_REQUIRED | {NodeType.DOCUMENT}
SESSION_ALLOWED = {NodeType.CASE, NodeType.WORK_ORDER, NodeType.PROPOSAL}


def written_by_session_actor(prov: Provenance) -> bool:
    """Agents and logged-in users write session-private records."""
    return prov.source is Source.AGENT or prov.actor.startswith("user:")


class Node(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    type: NodeType
    props: dict[str, Any]
    provenance: Provenance
    session_id: str | None = None
    event_time: datetime | None = None

    @model_validator(mode="after")
    def _check(self) -> "Node":
        id_type = parse_id(self.id)[0]
        if id_type is not self.type:
            raise ValueError(f"id {self.id!r} is a {id_type}, node type is {self.type}")
        self.props = PROPS_MODEL[self.type].model_validate(self.props).model_dump(mode="json")
        if self.type in EVENT_TIME_REQUIRED and self.event_time is None:
            raise ValueError(f"{self.type} nodes need event_time")
        if self.type not in EVENT_TIME_ALLOWED and self.event_time is not None:
            raise ValueError(f"{self.type} nodes take no event_time")
        if self.event_time is not None and self.event_time.tzinfo is None:
            raise ValueError("event_time must be timezone-aware (UTC)")
        if written_by_session_actor(self.provenance):
            if self.type not in SESSION_ALLOWED:
                raise ValueError(f"agents and users may not write {self.type} nodes")
        elif self.session_id is not None:
            raise ValueError("only agent- or user-written records carry a session_id")
        return self

    def typed_props(self) -> _Props:
        return PROPS_MODEL[self.type].model_validate(self.props)
