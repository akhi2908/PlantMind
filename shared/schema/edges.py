"""Graph edge models: `Edge(src, dst, type, props, provenance, session_id)`.

`EDGE_ENDPOINTS` lists which node types each edge type may connect. Any other pairing is rejected.
"""
from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from shared.provenance import Provenance
from shared.schema.ids import NodeType, node_type_of
from shared.schema.nodes import written_by_session_actor

N = NodeType


class EdgeType(StrEnum):
    CONTAINS = "contains"            # hierarchy: site > plant > unit > equipment > component
    HAS_TAG = "has_tag"              # equipment/component > tag
    FEEDS = "feeds"                  # process flow between plants, units or equipment
    AFFECTS = "affects"              # failure mode > equipment it can occur on
    INDICATED_BY = "indicated_by"    # failure mode > tag in its signature (props: direction, weight)
    DESCRIBES = "describes"          # document > asset
    SUPERSEDES = "supersedes"        # document > older revision
    FIRED_ON = "fired_on"            # alert > tag
    RAISED_FOR = "raised_for"        # alert > equipment
    SUGGESTS = "suggests"            # alert > failure mode (props: confidence)
    OPENED = "opened"                # alert > case
    CONCERNS = "concerns"            # case > equipment
    SUSPECTS = "suspects"            # case > failure mode (props: confidence)
    SPAWNED = "spawned"              # case > work order
    TARGETS = "targets"              # work order > equipment/component
    FOUND = "found"                  # work order > failure mode actually found at closure
    USED = "used"                    # work order > spare part (props: quantity)
    ASSIGNED_TO = "assigned_to"      # work order > role
    FITS = "fits"                    # spare part > equipment/component
    PROPOSED_FOR = "proposed_for"    # proposal > case
    RESULTED_IN = "resulted_in"      # proposal > work order (after approval)
    EXPLAINED_BY = "explained_by"    # alert > what explains it: the setpoint/mode tag of an operator change, or an
                                     # earlier alert it follows from (e.g. in a feeding plant). props: kind
                                     # ('operator_action' | 'upstream_alert'), event_time, lag_minutes, and for
                                     # operator actions previous, value


ASSETS = {N.PLANT, N.UNIT, N.EQUIPMENT, N.COMPONENT}

EDGE_ENDPOINTS: dict[EdgeType, set[tuple[NodeType, NodeType]]] = {
    EdgeType.CONTAINS: {(N.SITE, N.PLANT), (N.PLANT, N.UNIT), (N.UNIT, N.EQUIPMENT), (N.EQUIPMENT, N.COMPONENT)},
    EdgeType.HAS_TAG: {(N.EQUIPMENT, N.TAG), (N.COMPONENT, N.TAG)},
    EdgeType.FEEDS: {(N.PLANT, N.PLANT), (N.UNIT, N.UNIT), (N.EQUIPMENT, N.EQUIPMENT)},
    EdgeType.AFFECTS: {(N.FAILURE_MODE, N.EQUIPMENT), (N.FAILURE_MODE, N.COMPONENT)},
    EdgeType.INDICATED_BY: {(N.FAILURE_MODE, N.TAG)},
    EdgeType.DESCRIBES: {(N.DOCUMENT, t) for t in ASSETS | {N.SITE}},
    EdgeType.SUPERSEDES: {(N.DOCUMENT, N.DOCUMENT)},
    EdgeType.FIRED_ON: {(N.ALERT, N.TAG)},
    EdgeType.RAISED_FOR: {(N.ALERT, N.EQUIPMENT)},
    EdgeType.SUGGESTS: {(N.ALERT, N.FAILURE_MODE)},
    EdgeType.OPENED: {(N.ALERT, N.CASE)},
    EdgeType.CONCERNS: {(N.CASE, N.EQUIPMENT), (N.CASE, N.COMPONENT)},
    EdgeType.SUSPECTS: {(N.CASE, N.FAILURE_MODE)},
    EdgeType.SPAWNED: {(N.CASE, N.WORK_ORDER)},
    EdgeType.TARGETS: {(N.WORK_ORDER, N.EQUIPMENT), (N.WORK_ORDER, N.COMPONENT)},
    EdgeType.FOUND: {(N.WORK_ORDER, N.FAILURE_MODE)},
    EdgeType.USED: {(N.WORK_ORDER, N.SPARE_PART)},
    EdgeType.ASSIGNED_TO: {(N.WORK_ORDER, N.ROLE)},
    EdgeType.FITS: {(N.SPARE_PART, N.EQUIPMENT), (N.SPARE_PART, N.COMPONENT)},
    EdgeType.PROPOSED_FOR: {(N.PROPOSAL, N.CASE)},
    EdgeType.RESULTED_IN: {(N.PROPOSAL, N.WORK_ORDER)},
    EdgeType.EXPLAINED_BY: {(N.ALERT, N.TAG), (N.ALERT, N.ALERT)},
}


class Edge(BaseModel):
    model_config = ConfigDict(extra="forbid")

    src: str
    dst: str
    type: EdgeType
    props: dict[str, Any] = Field(default_factory=dict)
    provenance: Provenance
    session_id: str | None = None

    @model_validator(mode="after")
    def _check(self) -> "Edge":
        pair = (node_type_of(self.src), node_type_of(self.dst))
        if pair not in EDGE_ENDPOINTS[self.type]:
            raise ValueError(f"{self.type} edge cannot connect {pair[0]} to {pair[1]}")
        if written_by_session_actor(self.provenance) and self.session_id is None:
            raise ValueError("edges written by an agent or user need a session_id")
        if not written_by_session_actor(self.provenance) and self.session_id is not None:
            raise ValueError("only agent- or user-written edges carry a session_id")
        return self
