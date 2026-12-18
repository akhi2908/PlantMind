"""The Analytics catalog is the detectors that write alerts, and an edit there is what the next run uses."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from analytics import catalog
from analytics.config import for_pack
from analytics.run import DETECTOR_OF, METHODS
from shared.packs import load_pack


@pytest.fixture(autouse=True)
def isolated_overrides(monkeypatch, tmp_path):
    monkeypatch.setenv("PLANTMIND_ANALYTICS_OVERRIDES", str(tmp_path / "models.json"))


def test_catalog_is_every_alert_writer():
    models = catalog.list_models()["models"]
    assert [m["id"] for m in models] == ["baseline", "control_loop", "data_quality"]
    assert {m["id"] for m in models} == set(DETECTOR_OF.values())
    for m in models:
        assert m["method"] == METHODS[m["id"]]
        assert m["detects"] and m["writes"]
        spec = next(s for s in catalog.MODELS if s.id == m["id"])
        editable = set(catalog._editable(spec))
        named = [p["name"] for p in m["parameters"]]
        assert named == [n for _, names in spec.groups for n in names]
        assert set(named) == editable          # every scalar setting is on the edit form; nested ones are not
        assert "by_class" not in named
        keys = [p["name"] for p in m["parameters"] if p["key"]]
        assert keys == list(spec.key)
        assert all(p["value"] is not None and p["edited"] is False for p in m["parameters"])


def test_save_is_what_the_next_run_uses():
    pack = load_pack(catalog.pack_root())
    plants = [p.code for p in pack.manifest.plants]
    before = for_pack(pack, plants)
    z0 = before[plants[0]].baseline.z_on
    saved = catalog.save_model("baseline", {"z_on": z0 + 1.5, "sustain": "90min"})
    assert saved is not None
    z = next(p for p in saved["parameters"] if p["name"] == "z_on")
    sustain = next(p for p in saved["parameters"] if p["name"] == "sustain")
    assert z["value"] == z0 + 1.5 and z["edited"] is True
    assert sustain["value"] == "90min" and sustain["edited"] is True
    assert saved["edited"] is True

    after = for_pack(pack, plants)
    for code in plants:
        assert after[code].baseline.z_on == z0 + 1.5
        assert after[code].baseline.sustain == timedelta(minutes=90)
        assert after[code].baseline.z_off == before[code].baseline.z_off
        assert after[code].control_loop.sat_frac == before[code].control_loop.sat_frac

    # a value put back to the pack is dropped; a blank drops that edit
    catalog.save_model("baseline", {"z_on": z0, "sustain": ""})
    restored = for_pack(pack, plants)
    for code in plants:
        assert restored[code].baseline.z_on == z0
        assert restored[code].baseline.sustain == before[code].baseline.sustain
    assert catalog.model_detail("baseline")["edited"] is False


def test_reset_and_rejected_edits():
    catalog.save_model("data_quality", {"stuck_factor": 9})
    assert catalog.model_detail("data_quality")["edited"] is True
    reset = catalog.reset_model("data_quality")
    assert reset is not None and reset["edited"] is False
    assert next(p["value"] for p in reset["parameters"] if p["name"] == "stuck_factor") == 4.0

    with pytest.raises(catalog.SettingsError):
        catalog.save_model("baseline", {"z_on": -1})
    with pytest.raises(catalog.SettingsError):
        catalog.save_model("baseline", {"not_a_setting": 1})
    with pytest.raises(catalog.SettingsError):
        catalog.save_model("control_loop", {"sat_sustain": "soon"})
    assert catalog.save_model("nope", {"z_on": 5}) is None
    assert catalog.model_detail("baseline")["edited"] is False


def test_api_get_put_delete(monkeypatch):
    monkeypatch.setenv("PLANTMIND_AUTH", "dev")
    from agents import api as api_mod

    class Conn:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(api_mod, "connect", lambda: Conn())
    monkeypatch.setattr(api_mod, "_ctx", lambda conn, sid, user: object())
    client = TestClient(api_mod.app)
    headers = {"Authorization": "Bearer dev:vera:visitor"}

    assert client.get("/api/sessions/s1/analytics/models").status_code == 401
    listed = client.get("/api/sessions/s1/analytics/models", headers=headers)
    assert listed.status_code == 200
    assert [m["id"] for m in listed.json()["models"]] == ["baseline", "control_loop", "data_quality"]

    missing = client.get("/api/sessions/s1/analytics/models/explain", headers=headers)
    assert missing.status_code == 404

    put = client.put("/api/sessions/s1/analytics/models/control_loop", headers=headers,
                     json={"fields": {"track_z": 8}})
    assert put.status_code == 200
    assert put.json()["edited"] is True
    again = client.get("/api/sessions/s1/analytics/models/control_loop", headers=headers).json()
    track = next(p for p in again["parameters"] if p["name"] == "track_z")
    assert track["value"] == 8 and track["edited"] is True

    bad = client.put("/api/sessions/s1/analytics/models/control_loop", headers=headers,
                     json={"fields": {"track_z": 0}})
    assert bad.status_code == 422
    # the rejected edit did not replace the saved one
    still = client.get("/api/sessions/s1/analytics/models/control_loop", headers=headers).json()
    assert next(p["value"] for p in still["parameters"] if p["name"] == "track_z") == 8

    reset = client.delete("/api/sessions/s1/analytics/models/control_loop", headers=headers)
    assert reset.status_code == 200 and reset.json()["edited"] is False
