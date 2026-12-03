"""Node IDs: `<prefix>:<plant>:<local>` for plant-scoped nodes, `<prefix>:<local>` otherwise.

Examples: `eq:AMM:R-501`, `tag:AMM:PI-501`, `comp:AMM:K-201/bearing-de`, `site:demo`, `fm:fouling`,
`alert:ALR-000123`, `doc:MAN-K-201@B`. The hierarchy lives in `contains` edges, never in the ID.
"""
from __future__ import annotations

import re
from enum import StrEnum


class NodeType(StrEnum):
    SITE = "site"
    PLANT = "plant"
    UNIT = "unit"
    EQUIPMENT = "equipment"
    COMPONENT = "component"
    TAG = "tag"
    FAILURE_MODE = "failure_mode"
    DOCUMENT = "document"
    ALERT = "alert"
    CASE = "case"
    WORK_ORDER = "work_order"
    PROPOSAL = "proposal"
    SPARE_PART = "spare_part"
    ROLE = "role"


PREFIX: dict[NodeType, str] = {
    NodeType.SITE: "site", NodeType.PLANT: "plant", NodeType.UNIT: "unit", NodeType.EQUIPMENT: "eq",
    NodeType.COMPONENT: "comp", NodeType.TAG: "tag", NodeType.FAILURE_MODE: "fm", NodeType.DOCUMENT: "doc",
    NodeType.ALERT: "alert", NodeType.CASE: "case", NodeType.WORK_ORDER: "wo", NodeType.PROPOSAL: "prop",
    NodeType.SPARE_PART: "part", NodeType.ROLE: "role",
}
TYPE_OF_PREFIX = {v: k for k, v in PREFIX.items()}

# Plant-scoped types always carry a plant code; failure modes may (pack-specific) or may not (generic).
PLANT_SCOPED = {NodeType.UNIT, NodeType.EQUIPMENT, NodeType.COMPONENT, NodeType.TAG}
PLANT_OPTIONAL = {NodeType.FAILURE_MODE, NodeType.DOCUMENT, NodeType.SPARE_PART}
# Sequential record numbers, e.g. ALR-000123.
RECORD_CODE = {NodeType.ALERT: "ALR", NodeType.CASE: "CASE", NodeType.WORK_ORDER: "WO", NodeType.PROPOSAL: "PRP"}

PLANT_CODE = re.compile(r"^[A-Z][A-Z0-9]{1,7}$")
LOCAL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/@+\-]*$")   # no ':' or spaces


class IdError(ValueError):
    pass


def make_id(node_type: NodeType, local: str, plant: str | None = None) -> str:
    if not LOCAL.match(local):
        raise IdError(f"invalid local id {local!r}")
    if plant is not None and not PLANT_CODE.match(plant):
        raise IdError(f"invalid plant code {plant!r}")
    if node_type in PLANT_SCOPED and plant is None:
        raise IdError(f"{node_type} ids need a plant code")
    if node_type not in PLANT_SCOPED | PLANT_OPTIONAL and plant is not None:
        raise IdError(f"{node_type} ids take no plant code")
    prefix = PREFIX[node_type]
    return f"{prefix}:{plant}:{local}" if plant else f"{prefix}:{local}"


def parse_id(node_id: str) -> tuple[NodeType, str | None, str]:
    """Returns (type, plant or None, local)."""
    parts = node_id.split(":")
    if len(parts) not in (2, 3) or parts[0] not in TYPE_OF_PREFIX:
        raise IdError(f"invalid node id {node_id!r}")
    node_type = TYPE_OF_PREFIX[parts[0]]
    plant, local = (parts[1], parts[2]) if len(parts) == 3 else (None, parts[1])
    make_id(node_type, local, plant)   # validates
    return node_type, plant, local


def node_type_of(node_id: str) -> NodeType:
    return parse_id(node_id)[0]


def record_id(node_type: NodeType, number: int) -> str:
    """Readable sequential record id, e.g. record_id(NodeType.ALERT, 123) -> 'alert:ALR-000123'."""
    return make_id(node_type, f"{RECORD_CODE[node_type]}-{number:06d}")


def tag_id(plant: str, historian_tag: str) -> str:
    """Graph id of a historian tag; the prefixed historian name `AMM:PI-501` is what TimescaleDB stores."""
    return make_id(NodeType.TAG, historian_tag, plant)


def series_key(plant: str, historian_tag: str) -> str:
    """Key of a tag in the time-series store: the site-historian prefixed name, e.g. 'AMM:PI-501'."""
    return f"{plant}:{historian_tag}"


def series_key_of_tag_id(node_id: str) -> str:
    node_type, plant, local = parse_id(node_id)
    if node_type is not NodeType.TAG:
        raise IdError(f"{node_id!r} is not a tag id")
    return f"{plant}:{local}"
