"""Analytics section of the pack format: durations, defaults merged with plant overrides, validation."""
import shutil
from datetime import timedelta

import pytest
import yaml
from pydantic import ValidationError

from shared.packs import analytics_settings, load_pack, validate_pack
from shared.schema.pack import AnalyticsSection, OperatingState

from .conftest import PACK


def test_durations():
    s = AnalyticsSection.model_validate({"defaults": {"baseline": {
        "baseline": "3d", "sustain": "1h", "clear_after": "90min", "step": 600}}})
    b = s.defaults.baseline
    assert (b.baseline, b.sustain, b.clear_after, b.step) == (
        timedelta(days=3), timedelta(hours=1), timedelta(minutes=90), timedelta(minutes=10))
    with pytest.raises(ValidationError):
        AnalyticsSection.model_validate({"defaults": {"baseline": {"sustain": "1 hour"}}})
    with pytest.raises(ValidationError):
        AnalyticsSection.model_validate({"defaults": {"baseline": {"zon": 4}}})        # unknown setting


def test_state_condition_needs_one_bound():
    base = {"id": "s", "name": "s", "explains": ["T-1"]}
    OperatingState.model_validate({**base, "when": {"tag": "T-1", "above": 1}})
    for when in ({"tag": "T-1"}, {"tag": "T-1", "above": 1, "below": 2}):
        with pytest.raises(ValidationError):
            OperatingState.model_validate({**base, "when": when})


def _pack_with(tmp_path, analytics: dict):
    root = tmp_path / "pack"
    shutil.copytree(PACK, root)
    m = yaml.safe_load((root / "pack.yaml").read_text())
    m["analytics"] = analytics
    (root / "pack.yaml").write_text(yaml.safe_dump(m))
    return load_pack(root)


def test_plant_overrides_defaults_field_by_field(tmp_path):
    plant = load_pack(PACK).manifest.plants[0].code
    pack = _pack_with(tmp_path, {
        "defaults": {"baseline": {"z_on": 5, "z_off": 2.5}, "cases": {"threshold": 0.6}},
        "plants": {plant: {"baseline": {"z_on": 6}}}})
    s = analytics_settings(pack, plant)
    assert (s.baseline.z_on, s.baseline.z_off, s.cases.threshold, s.baseline.sustain) == (6, 2.5, 0.6, None)
    other = [p.code for p in pack.manifest.plants if p.code != plant]
    if other:
        assert analytics_settings(pack, other[0]).baseline.z_on == 5
    empty = analytics_settings(_pack_with(tmp_path / "x", {}), plant)
    assert empty.baseline.z_on is None and empty.operating_states == []


def test_validator_checks_operating_states(tmp_path):
    pack = load_pack(PACK)
    plant = pack.manifest.plants[0].code
    tag = pack.registries[plant].units[0].equipment[0].tags[0]
    state = {"id": "s1", "name": "State", "when": {"tag": tag, "above": 1}, "explains": [tag, "NOPE-9"]}
    bad = _pack_with(tmp_path, {"plants": {plant: {"operating_states": [state, state]},
                                           "XX": {}}})
    rep = validate_pack(bad)
    errors = rep.errors
    assert rep.warnings == ["analytics: settings for plant XX, which the pack does not list"], rep.warnings
    assert sorted(errors) == sorted([
        f"analytics: {plant}: duplicate operating state s1",
        f"analytics: {plant}: operating state s1 names unknown tag NOPE-9",
        f"analytics: {plant}: operating state s1 names unknown tag NOPE-9",
    ]), errors
