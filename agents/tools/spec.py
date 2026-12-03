"""Shared contract #5 (part): agent tool signatures. Inputs and outputs are Pydantic models, so the same
schemas can back an MCP wrapper later. Every tool runs inside a session: it sees only what that session's
clock and scope allow.

Phase 0 defines the three tools of the thin slice. New tools are added here, through the contract-change
rule (one session at a time).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class _M(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---------- get_tag_history ----------

class TagHistoryInput(_M):
    tag_id: str = Field(description="Tag node id, e.g. tag:<PLANT>:<TAG>")
    hours_back: float = Field(default=24, gt=0, le=24 * 60, description="Window ending at the plant clock")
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
    hours_back: float = Field(default=72, gt=0, le=24 * 60)
    limit: int = Field(default=20, ge=1, le=100)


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


class FindAlertsOutput(_M):
    plant_time: datetime
    alerts: list[AlertSummary]
