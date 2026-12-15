"""Track E: the agent API the web UI uses. Login and roles, session ownership, and read endpoints capped at the
session clock (plant, alerts with explanations, cases, proposals, jumps of the time machine)."""
import time
from datetime import datetime, timedelta

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from agents import auth, read
from agents.api import app
from knowledge.graph import PostgresGraph
from shared.data import clock
from shared.provenance import from_agent, from_analytic, from_pack
from shared.schema import Edge, EdgeType, Node, NodeType
from simulator_service.writer import load_run

from .conftest import DEMO_START, synthetic_run

VISITOR = {"Authorization": "Bearer dev:vera:visitor"}
APPROVER = {"Authorization": "Bearer dev:alex:approver"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("PLANTMIND_AUTH", "dev")
    return TestClient(app)


# ---------------------------------------------------------------- login (no database)

def test_no_login_configured_is_503(monkeypatch):
    for k in ("PLANTMIND_AUTH", "CLERK_PUBLISHABLE_KEY", "CLERK_JWT_KEY"):
        monkeypatch.delenv(k, raising=False)
    assert TestClient(app).get("/api/me", headers=VISITOR).status_code == 503


def test_dev_login_and_roles(client):
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers={"Authorization": "Bearer nonsense"}).status_code == 401
    assert client.get("/api/me", headers=VISITOR).json() == {"user_id": "dev_vera", "role": "visitor",
                                                              "is_approver": False}
    assert client.get("/api/me", headers=APPROVER).json()["is_approver"] is True
    # unknown roles fall back to visitor
    assert client.get("/api/me", headers={"Authorization": "Bearer dev:x:admin"}).json()["role"] == "visitor"


def _keypair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.public_key().public_bytes(serialization.Encoding.PEM,
                                        serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    return key, pem


def test_clerk_token_verified_and_role_read(monkeypatch):
    key, pem = _keypair()
    monkeypatch.delenv("PLANTMIND_AUTH", raising=False)
    monkeypatch.setenv("CLERK_JWT_KEY", pem)
    c = TestClient(app)

    def token(k=key, **claims):
        body = {"sub": "user_123", "exp": int(time.time()) + 60, **claims}
        return {"Authorization": "Bearer " + jwt.encode(body, k, algorithm="RS256")}

    assert c.get("/api/me", headers=token(metadata={"role": "approver"})).json()["role"] == "approver"
    assert c.get("/api/me", headers=token()).json() == {"user_id": "user_123", "role": "visitor",
                                                        "is_approver": False}
    other, _ = _keypair()
    assert c.get("/api/me", headers=token(k=other)).status_code == 401              # wrong signer
    assert c.get("/api/me", headers=token(exp=int(time.time()) - 600)).status_code == 401   # expired
    # a client clock up to a minute ahead (a Docker VM lagging after sleep) is tolerated; further is not
    assert c.get("/api/me", headers=token(iat=int(time.time()) + 30)).status_code == 200
    assert c.get("/api/me", headers=token(iat=int(time.time()) + 300)).status_code == 401
    assert c.get("/api/me", headers=VISITOR).status_code == 401                      # dev tokens refused
    monkeypatch.setenv("CLERK_AUTHORIZED_PARTIES", "https://demo.example")
    assert c.get("/api/me", headers=token(azp="https://evil.example")).status_code == 401
    assert c.get("/api/me", headers=token(azp="https://demo.example")).status_code == 200


def test_jwks_url_from_publishable_key():
    import base64
    pk = "pk_test_" + base64.b64encode(b"able-fox-12.clerk.accounts.dev$").decode().rstrip("=")
    assert auth.jwks_url(pk) == "https://able-fox-12.clerk.accounts.dev/.well-known/jwks.json"


# ---------------------------------------------------------------- a small site in the database



@pytest.fixture
def site(conn, db_url, monkeypatch):
    """Plant TST (one unit, one piece of equipment with TI-1) fed by plant UP. Over 2 days: a fault alert at
    hour 5 opens a case; at hour 29 an alert on UP, and at hour 30 one on TST explained by it; a proposal at
    hour 6 expires at hour 12."""
    monkeypatch.setenv("PLANTMIND_DATABASE_URL", db_url)
    read.clear_cache()
    load_run(conn, "TST", synthetic_run(days=2), DEMO_START)
    start, _ = clock.run_window(conn)
    g = PostgresGraph(conn)
    pk = from_pack("test")
    for n in [Node(id="plant:TST", type=NodeType.PLANT, props={"name": "Test plant", "code": "TST"}, provenance=pk),
              Node(id="plant:UP", type=NodeType.PLANT, props={"name": "Feeding plant", "code": "UP"}, provenance=pk),
              Node(id="unit:TST:u1", type=NodeType.UNIT, props={"name": "Unit one"}, provenance=pk),
              Node(id="unit:UP:u0", type=NodeType.UNIT, props={"name": "Unit zero"}, provenance=pk),
              Node(id="eq:TST:E-1", type=NodeType.EQUIPMENT,
                   props={"name": "Thing one", "equipment_class": "vessel"}, provenance=pk),
              Node(id="eq:UP:E-0", type=NodeType.EQUIPMENT,
                   props={"name": "Thing zero", "equipment_class": "vessel"}, provenance=pk),
              Node(id="tag:TST:TI-1", type=NodeType.TAG,
                   props={"description": "test temperature", "units": "degC", "role": "IND", "range_lo": 0,
                          "range_hi": 100, "series_key": "TST:TI-1"}, provenance=pk),
              Node(id="fm:test-mode", type=NodeType.FAILURE_MODE,
                   props={"name": "Test mode", "description": "goes wrong"}, provenance=pk)]:
        g.upsert_node(n)
    for s, d, t in [("plant:TST", "unit:TST:u1", EdgeType.CONTAINS), ("unit:TST:u1", "eq:TST:E-1", EdgeType.CONTAINS),
                    ("plant:UP", "unit:UP:u0", EdgeType.CONTAINS), ("unit:UP:u0", "eq:UP:E-0", EdgeType.CONTAINS),
                    ("eq:TST:E-1", "tag:TST:TI-1", EdgeType.HAS_TAG), ("plant:UP", "plant:TST", EdgeType.FEEDS)]:
        g.add_edge(Edge(src=s, dst=d, type=t, provenance=pk))
    an = from_analytic("baseline", 0.8)

    def alert(i, hour, eq, **props):
        aid = f"alert:ALR-{i:06d}"
        g.upsert_node(Node(id=aid, type=NodeType.ALERT, event_time=start + timedelta(hours=hour), provenance=an,
                           props={"severity": "medium", "detector": "baseline", "message": f"alert {i}", **props}))
        g.add_edge(Edge(src=aid, dst=eq, type=EdgeType.RAISED_FOR, provenance=an))
        return aid

    a1 = alert(1, 5, "eq:TST:E-1", cleared_at=(start + timedelta(hours=40)).isoformat())
    g.add_edge(Edge(src=a1, dst="tag:TST:TI-1", type=EdgeType.FIRED_ON, props={"direction": "up"}, provenance=an))
    g.add_edge(Edge(src=a1, dst="fm:test-mode", type=EdgeType.SUGGESTS, props={"confidence": 0.7}, provenance=an))
    g.upsert_node(Node(id="case:CASE-000001", type=NodeType.CASE, event_time=start + timedelta(hours=5),
                       provenance=an, props={"title": "Suspected test mode",
                                             "closed_at": (start + timedelta(hours=40)).isoformat()}))
    g.add_edge(Edge(src=a1, dst="case:CASE-000001", type=EdgeType.OPENED, provenance=an))
    g.add_edge(Edge(src="case:CASE-000001", dst="eq:TST:E-1", type=EdgeType.CONCERNS, provenance=an))
    g.add_edge(Edge(src="case:CASE-000001", dst="fm:test-mode", type=EdgeType.SUSPECTS, props={"confidence": 0.7},
                    provenance=an))
    a2 = alert(2, 29, "eq:UP:E-0")
    a3 = alert(3, 30, "eq:TST:E-1", explanation="upstream_plant")
    g.add_edge(Edge(src=a3, dst=a2, type=EdgeType.EXPLAINED_BY, provenance=an,
                    props={"kind": "upstream_alert", "lag_minutes": 60}))
    ag = from_agent("tester", 0.6)
    g.upsert_node(Node(id="prop:PRP-000001", type=NodeType.PROPOSAL, event_time=start + timedelta(hours=6),
                       provenance=ag, props={"kind": "work_order", "title": "Inspect thing one", "reason": "alert 1",
                                             "requested_by": "agent:tester",
                                             "expires_at": (start + timedelta(hours=12)).isoformat()}))
    g.add_edge(Edge(src="prop:PRP-000001", dst="case:CASE-000001", type=EdgeType.PROPOSED_FOR, provenance=ag))
    return start


def _eq(plant: dict) -> dict:
    tst = next(p for p in plant["plants"] if p["code"] == "TST")
    return tst["units"][0]["equipment"][0]


def _session(client, headers=VISITOR):
    sid = client.post("/api/sessions", json={"mode": "replay", "speed": 0}, headers=headers).json()["session_id"]
    client.post(f"/api/sessions/{sid}/clock", json={"action": "pause"}, headers=headers)
    return sid


def _seek(client, sid, t, headers=VISITOR):
    r = client.post(f"/api/sessions/{sid}/clock", json={"action": "seek", "time": t.isoformat()}, headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.db
def test_sessions_belong_to_their_user(client, site):
    sid = _session(client, VISITOR)
    assert client.get(f"/api/sessions/{sid}/clock", headers=VISITOR).status_code == 200
    assert client.get(f"/api/sessions/{sid}/clock", headers=APPROVER).status_code == 404
    assert client.get(f"/api/sessions/{sid}/cases", headers=APPROVER).status_code == 404


@pytest.mark.db
def test_reads_capped_at_session_clock(client, site):
    start = site
    sid = _session(client)
    _seek(client, sid, start + timedelta(hours=4))
    base = f"/api/sessions/{sid}"
    assert client.get(f"{base}/alerts", headers=VISITOR).json()["alerts"] == []
    assert client.get(f"{base}/cases", headers=VISITOR).json()["cases"] == []
    assert client.get(f"{base}/cases/case:CASE-000001", headers=VISITOR).status_code == 404
    tr = client.get(f"{base}/trend", params={"tag_id": "tag:TST:TI-1", "hours": 48}, headers=VISITOR).json()
    assert max(datetime.fromisoformat(t) for t, _ in tr["points"]) == start + timedelta(hours=4)
    plant = client.get(f"{base}/plant", headers=VISITOR).json()
    eq = _eq(plant)
    assert eq["id"] == "eq:TST:E-1" and eq["status"] == "ok"
    assert datetime.fromisoformat(eq["tags"][0]["time"]) <= start + timedelta(hours=4)


@pytest.mark.db
def test_jump_to_case_then_case_detail(client, site):
    start = site
    sid = _session(client)
    _seek(client, sid, start + timedelta(hours=1))
    base = f"/api/sessions/{sid}"
    st = client.post(f"{base}/clock", json={"action": "jump", "target": "case"}, headers=VISITOR).json()
    assert st["jumped"] and st["mode"] == "replay" and st["now"] == (start + timedelta(hours=5)).isoformat()
    cases = client.get(f"{base}/cases", headers=VISITOR).json()["cases"]
    assert [c["id"] for c in cases] == ["case:CASE-000001"] and cases[0]["status"] == "open"
    c = client.get(f"{base}/cases/case:CASE-000001", headers=VISITOR).json()
    assert c["suspected_failure_modes"][0] == {"id": "fm:test-mode", "label": "Test mode", "confidence": 0.7}
    assert [e["id"] for e in c["evidence"]] == ["alert:ALR-000001"]
    assert c["evidence"][0]["active"] and c["closed_at"] is None          # closing is in the future
    assert [p["id"] for p in c["proposals"]] == []                        # proposal is at hour 6
    assert {t["kind"] for t in c["timeline"]} == {"alert", "case_opened"}
    eq = _eq(client.get(f"{base}/plant", headers=VISITOR).json())
    assert eq["status"] == "fault" and eq["alerts"][0]["id"] == "alert:ALR-000001"
    # a lead time jumps before the record and plays, so the user watches it appear
    _seek(client, sid, start + timedelta(hours=1))
    st = client.post(f"{base}/clock", json={"action": "jump", "target": "case", "lead_minutes": 30},
                     headers=VISITOR).json()
    assert st["playing"] and st["now"] < (start + timedelta(hours=5)).isoformat()


@pytest.mark.db
def test_jump_with_nothing_ahead_rewinds_to_latest(client, site):
    # on a live clock there is no future: the jump rewinds to the most recent record instead
    start = site
    sid = client.post("/api/sessions", json={"mode": "live"}, headers=VISITOR).json()["session_id"]
    base = f"/api/sessions/{sid}"
    st = client.post(f"{base}/clock", json={"action": "jump", "target": "case"}, headers=VISITOR).json()
    assert st["jumped"] and st["mode"] == "replay"
    assert timedelta(0) <= datetime.fromisoformat(st["now"]) - (start + timedelta(hours=5)) < timedelta(minutes=10)


@pytest.mark.db
def test_upstream_alert_shown_as_explained(client, site):
    start = site
    sid = _session(client)
    base = f"/api/sessions/{sid}"
    st = client.post(f"{base}/clock", json={"action": "jump", "target": "upstream"}, headers=VISITOR).json()
    assert st["now"] == (start + timedelta(hours=30)).isoformat()
    a = client.get(f"{base}/alerts", params={"kind": "upstream"}, headers=VISITOR).json()["alerts"]
    assert len(a) == 1 and a[0]["plant"] == "TST" and a[0]["kind"] == "upstream"
    assert a[0]["explained_by"] == [{"id": "alert:ALR-000002", "type": "alert", "label": "alert 2", "plant": "UP",
                                     "kind": "upstream_alert", "event_time": None, "lag_minutes": 60,
                                     "previous": None, "value": None}]
    faults = client.get(f"{base}/alerts", params={"kind": "fault", "plant": "TST"}, headers=VISITOR).json()
    assert [x["id"] for x in faults["alerts"]] == ["alert:ALR-000001"]


@pytest.mark.db
def test_proposals_and_who_may_decide(client, site):
    start = site
    sid_v = _session(client, VISITOR)
    _seek(client, sid_v, start + timedelta(hours=7))
    base = f"/api/sessions/{sid_v}"
    p = client.get(f"{base}/proposals", headers=VISITOR).json()["proposals"]
    assert [(x["id"], x["status"], x["case_id"]) for x in p] == [("prop:PRP-000001", "pending",
                                                                    "case:CASE-000001")]
    r = client.post(f"{base}/proposals/prop:PRP-000001/decision", json={"decision": "approve"},
                    headers=VISITOR)
    assert r.status_code == 403
    sid_a = _session(client, APPROVER)
    _seek(client, sid_a, start + timedelta(hours=7), APPROVER)
    r = client.post(f"/api/sessions/{sid_a}/proposals/prop:PRP-000001/decision", json={"decision": "approve"},
                    headers=APPROVER)
    assert r.status_code != 403                       # passes the role check; the rules are approvals.py's
    _seek(client, sid_v, start + timedelta(hours=13))
    p = client.get(f"{base}/proposals", headers=VISITOR).json()["proposals"]
    assert p[0]["status"] == "expired"


@pytest.mark.db
def test_graph_and_nodes(client, site):
    sid = _session(client)
    base = f"/api/sessions/{sid}"
    g = client.get(f"{base}/graph", params={"node_id": "eq:TST:E-1", "depth": 1}, headers=VISITOR).json()
    assert {n["id"] for n in g["nodes"]} == {"eq:TST:E-1", "unit:TST:u1", "tag:TST:TI-1"}   # alerts not yet
    assert client.get(f"{base}/graph", params={"node_id": "case:CASE-000001"}, headers=VISITOR).status_code == 404
    assert [n["id"] for n in client.get(f"{base}/nodes", params={"type": "plant"}, headers=VISITOR).json()] == \
        ["plant:TST", "plant:UP"]
    assert client.get(f"{base}/nodes", params={"type": "nope"}, headers=VISITOR).status_code == 422


@pytest.mark.db
def test_chat_history_only_for_the_session_owner(client, site):
    sid = _session(client)
    assert client.get(f"/api/sessions/{sid}/chat", headers=VISITOR).json() == []
    other = {"Authorization": "Bearer dev:someone-else:visitor"}
    assert client.get(f"/api/sessions/{sid}/chat", headers=other).status_code == 404
    assert client.get(f"/api/sessions/{sid}/chat").status_code == 401
