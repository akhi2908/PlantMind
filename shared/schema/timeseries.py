"""Time-series models, aligned to ProcessSimulator's data contract (historian.parquet, tags.csv).

Store layout (see shared/migrations): `ts_tags` (tag dictionary) and `ts_points` (TimescaleDB hypertable,
long format). The key is the site-historian prefixed tag name, e.g. 'AMM:PI-501'.
"""
from __future__ import annotations

from datetime import datetime
from enum import IntEnum

from pydantic import BaseModel, ConfigDict

from shared.schema.nodes import TagRole


class Quality(IntEnum):
    GOOD = 0
    UNCERTAIN = 1
    BAD = 2


class TagSpec(BaseModel):
    """One row of a tag dictionary, without the plant prefix."""
    model_config = ConfigDict(extra="forbid")

    tag: str
    description: str
    units: str
    range_lo: float | None = None
    range_hi: float | None = None
    instrument_class: str | None = None
    role: TagRole
    loop: str | None = None
    dcs_node: str | None = None


class TagPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    series_key: str
    timestamp: datetime
    value: float | None
    quality: Quality


class OperatorEvent(BaseModel):
    """A setpoint or mode change, derived from SP/MODE tags (as ProcessSimulator's Historian.events())."""
    model_config = ConfigDict(extra="forbid")

    series_key: str
    timestamp: datetime
    previous: float
    value: float
