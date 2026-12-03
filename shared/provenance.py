"""Provenance: every record written to the graph says where it came from and how sure we are.

Writers build a `Provenance` with one of the helpers below and attach it to the node or edge. The graph
interface rejects writes without one.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Source(StrEnum):
    SENSOR = "sensor"          # measured plant data
    SIMULATOR = "simulator"    # produced by a simulator adapter (structure from run folders)
    ANALYTIC = "analytic"      # an analytics job (detector, matcher, model)
    AGENT = "agent"            # an LLM agent
    HUMAN = "human"            # a person: curated pack data, approvals


class Provenance(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    source: Source
    confidence: float = Field(ge=0.0, le=1.0)
    actor: str = Field(min_length=1, description="Who wrote it: detector name, agent name, user id, pack name")
    method: str | None = Field(default=None, description="Optional: how, e.g. 'baseline-deviation v1'")
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc),
                                  description="Wall-clock time of the write (not plant time)")


def from_pack(pack: str) -> Provenance:
    """Curated, reviewed pack data (registry, failure modes)."""
    return Provenance(source=Source.HUMAN, confidence=1.0, actor=f"pack:{pack}", method="curated")


def from_simulator(adapter: str) -> Provenance:
    return Provenance(source=Source.SIMULATOR, confidence=1.0, actor=f"adapter:{adapter}")


def from_analytic(job: str, confidence: float, method: str | None = None) -> Provenance:
    return Provenance(source=Source.ANALYTIC, confidence=confidence, actor=f"analytic:{job}", method=method)


def from_agent(agent: str, confidence: float, method: str | None = None) -> Provenance:
    return Provenance(source=Source.AGENT, confidence=confidence, actor=f"agent:{agent}", method=method)


def from_human(user: str, method: str | None = None) -> Provenance:
    return Provenance(source=Source.HUMAN, confidence=1.0, actor=f"user:{user}", method=method)
