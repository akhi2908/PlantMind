"""Shared contract #1: the core schema. Every service imports these models; do not define parallel ones."""
from shared.schema.edges import EDGE_ENDPOINTS, Edge, EdgeType
from shared.schema.ids import NodeType, make_id, parse_id, record_id, series_key, series_key_of_tag_id, tag_id
from shared.schema.nodes import PROPS_MODEL, Node
from shared.schema.timeseries import OperatorEvent, Quality, TagPoint, TagSpec

__all__ = ["EDGE_ENDPOINTS", "Edge", "EdgeType", "NodeType", "make_id", "parse_id", "record_id", "series_key",
           "series_key_of_tag_id", "tag_id", "PROPS_MODEL", "Node", "OperatorEvent", "Quality", "TagPoint",
           "TagSpec"]
