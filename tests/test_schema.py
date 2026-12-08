from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from shared.provenance import from_agent, from_analytic, from_human, from_pack
from shared.schema import Edge, EdgeType, Node, NodeType, make_id, parse_id, record_id, series_key_of_tag_id, tag_id
from shared.schema.ids import IdError

T = datetime(2026, 1, 5, 12, tzinfo=timezone.utc)


def test_ids_round_trip():
    assert make_id(NodeType.EQUIPMENT, "R-501", "AMM") == "eq:AMM:R-501"
    assert parse_id("comp:AMM:K-201/bearing-de") == (NodeType.COMPONENT, "AMM", "K-201/bearing-de")
    assert parse_id("fm:fouling") == (NodeType.FAILURE_MODE, None, "fouling")
    assert record_id(NodeType.ALERT, 123) == "alert:ALR-000123"
    assert series_key_of_tag_id(tag_id("AMM", "TIC-302.PV")) == "AMM:TIC-302.PV"


@pytest.mark.parametrize("bad", ["eq:R-501", "alert:AMM:ALR-1", "xx:AMM:R-501", "eq:amm:R-501", "tag:AMM:a b",
                                 "tag:AMM:x:y"])
def test_bad_ids(bad):
    with pytest.raises(IdError):
        parse_id(bad)


def test_node_props_validated():
    n = Node(id="eq:AMM:R-501", type=NodeType.EQUIPMENT, provenance=from_pack("p"),
             props={"name": "Reactor", "equipment_class": "reactor"})
    assert n.props["criticality"] == "medium"
    with pytest.raises(ValidationError):
        Node(id="eq:AMM:R-501", type=NodeType.EQUIPMENT, provenance=from_pack("p"), props={"name": "x"})
    with pytest.raises(ValidationError):   # id type must match node type
        Node(id="eq:AMM:R-501", type=NodeType.UNIT, provenance=from_pack("p"), props={"name": "x"})


def test_event_time_rules():
    with pytest.raises(ValidationError):
        Node(id="alert:ALR-000001", type=NodeType.ALERT, provenance=from_analytic("x", 0.5),
             props={"severity": "low", "detector": "x", "message": "m"})
    with pytest.raises(ValidationError):
        Node(id="eq:AMM:R-501", type=NodeType.EQUIPMENT, provenance=from_pack("p"), event_time=T,
             props={"name": "x", "equipment_class": "reactor"})


def test_session_rules():
    case = {"title": "t"}
    # contracts-v2: agent plant records are shared by default, or private to one conversation
    Node(id="case:CASE-000001", type=NodeType.CASE, provenance=from_agent("a", 0.6), event_time=T, props=case)
    Node(id="case:CASE-000001", type=NodeType.CASE, provenance=from_agent("a", 0.6), event_time=T, props=case,
         session_id="s-1")
    with pytest.raises(ValidationError):        # shared writers must not set one
        Node(id="case:CASE-000001", type=NodeType.CASE, provenance=from_analytic("a", 0.6), event_time=T,
             props=case, session_id="s-1")
    with pytest.raises(ValidationError):        # agents may not write assets
        Node(id="eq:AMM:R-501", type=NodeType.EQUIPMENT, provenance=from_agent("a", 0.9), session_id="s-1",
             props={"name": "x", "equipment_class": "reactor"})
    with pytest.raises(ValidationError):        # users neither
        Node(id="eq:AMM:R-501", type=NodeType.EQUIPMENT, provenance=from_human("u1"), session_id="s-1",
             props={"name": "x", "equipment_class": "reactor"})


def test_edge_endpoints():
    Edge(src="unit:AMM:loop", dst="eq:AMM:R-501", type=EdgeType.CONTAINS, provenance=from_pack("p"))
    with pytest.raises(ValidationError):
        Edge(src="eq:AMM:R-501", dst="unit:AMM:loop", type=EdgeType.CONTAINS, provenance=from_pack("p"))
    # contracts-v2: agent edges may be shared (no session_id); analytic edges may not carry one
    Edge(src="case:CASE-000001", dst="fm:AMM:fouling", type=EdgeType.SUSPECTS, provenance=from_agent("a", 0.5))
    with pytest.raises(ValidationError):
        Edge(src="case:CASE-000001", dst="fm:AMM:fouling", type=EdgeType.SUSPECTS,
             provenance=from_analytic("a", 0.5), session_id="s-1")


def test_alert_explanation_and_case_remaining_life():
    a = from_analytic("x", 0.5)
    n = Node(id="alert:ALR-000001", type=NodeType.ALERT, provenance=a, event_time=T,
             props={"severity": "low", "detector": "x", "message": "m"})
    assert n.props["category"] == "process" and n.props["explanation"] is None
    Node(id="alert:ALR-000002", type=NodeType.ALERT, provenance=a, event_time=T,
         props={"severity": "low", "detector": "x", "message": "m", "category": "data_quality",
                "explanation": "upstream_plant"})
    with pytest.raises(ValidationError):
        Node(id="alert:ALR-000003", type=NodeType.ALERT, provenance=a, event_time=T,
             props={"severity": "low", "detector": "x", "message": "m", "explanation": "because"})
    Edge(src="alert:ALR-000002", dst="alert:ALR-000001", type=EdgeType.EXPLAINED_BY, provenance=a,
         props={"kind": "upstream_alert", "lag_minutes": 12})
    Edge(src="alert:ALR-000002", dst="tag:AMM:FIC-101.SP", type=EdgeType.EXPLAINED_BY, provenance=a)
    with pytest.raises(ValidationError):
        Edge(src="alert:ALR-000002", dst="eq:AMM:R-501", type=EdgeType.EXPLAINED_BY, provenance=a)
    c = Node(id="case:CASE-000001", type=NodeType.CASE, provenance=a, event_time=T,
             props={"title": "t", "remaining_life": {"tag_id": "tag:AMM:TI-404", "limit": 40.0, "estimated_at": T,
                                                     "reaches_limit_at": T, "hours_left": 0.0,
                                                     "rate_per_day": 1.5, "method": "linear"}})
    assert c.typed_props().remaining_life.limit == 40.0
