"""Usage dashboard API: spend ledger fields and role-scoped reads."""
import pytest
from fastapi.testclient import TestClient

from agents.api import app
from shared.llm_budget import Budget
from simulator_service.writer import load_run

from .conftest import DEMO_START, synthetic_run

VISITOR = {"Authorization": "Bearer dev:vera:visitor"}
APPROVER = {"Authorization": "Bearer dev:alex:approver"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("PLANTMIND_AUTH", "dev")
    return TestClient(app)


@pytest.mark.db
def test_usage_endpoint_sums_tokens_and_respects_roles(client, conn, db_url, monkeypatch):
    monkeypatch.setenv("PLANTMIND_DATABASE_URL", db_url)
    # Sessions need at least one run so the plant clock can start.
    load_run(conn, "TST", synthetic_run(days=1), DEMO_START)

    # Seed spend: own chat, other chat, plant.
    Budget("chat:dev_vera:2099-01-01", 2.0, conn=conn).charge(
        "claude-opus-5-5",
        {"input_tokens": 1000, "output_tokens": 500},
        note="own", agent="diagnostics", session_id="s-vera")
    Budget("chat:dev_other:2099-01-01", 2.0, conn=conn).charge(
        "claude-opus-5-5",
        {"input_tokens": 2000, "output_tokens": 0},
        note="other", agent="operations")
    Budget("plant:2099-01-01", 3.0, conn=conn).charge(
        "claude-opus-5-5",
        {"input_tokens": 3000, "output_tokens": 100},
        note="plant", agent="reliability")

    sid_r = client.post("/api/sessions", json={"mode": "replay", "speed": 0}, headers=VISITOR)
    assert sid_r.status_code == 200, sid_r.text
    sid = sid_r.json()["session_id"]
    r = client.get(f"/api/sessions/{sid}/usage?days=90", headers=VISITOR)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"]["calls"] >= 2
    agents = {row["agent"] for row in body["by_agent"]}
    assert "diagnostics" in agents and "reliability" in agents
    assert "operations" not in agents  # other user's chat hidden from visitor
    assert body["caps"]["chat_usd"] == 2.0 and body["caps"]["plant_usd"] == 3.0
    notes = {row["note"] for row in body["recent"]}
    assert "own" in notes and "plant" in notes and "other" not in notes

    sid_a_r = client.post("/api/sessions", json={"mode": "replay", "speed": 0}, headers=APPROVER)
    assert sid_a_r.status_code == 200, sid_a_r.text
    sid_a = sid_a_r.json()["session_id"]
    ra = client.get(f"/api/sessions/{sid_a}/usage?days=90", headers=APPROVER)
    assert ra.status_code == 200
    assert "operations" in {row["agent"] for row in ra.json()["by_agent"]}
