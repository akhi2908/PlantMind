"""KPI section of the pack format: parsing, evaluation and validation."""
import math
import shutil

import pytest
import yaml

from shared.packs import KpiExpressionError, evaluate_kpi, kpi_tags, load_pack, validate_pack
from shared.schema.pack import KpiSpec

from .conftest import PACK


def kpi(expr: str, plant: str = "P1") -> KpiSpec:
    return KpiSpec(id="k", plant=plant, name="k", category="production", units="t/d", expression=expr)


def test_expression_tags_and_evaluation():
    k = kpi("{FI-1} * 24 / max({OTHER:FI-2.PV}, 1)")
    assert kpi_tags(k) == [("P1", "FI-1"), ("OTHER", "FI-2.PV")]
    assert evaluate_kpi(k, {("P1", "FI-1"): 10.0, ("OTHER", "FI-2.PV"): 4.0}) == 60.0
    assert math.isnan(evaluate_kpi(k, {("P1", "FI-1"): 10.0}))                 # missing value
    assert math.isnan(evaluate_kpi(kpi("{A} / {B}"), {("P1", "A"): 1.0, ("P1", "B"): 0.0}))


@pytest.mark.parametrize("bad", ["__import__('os')", "{A}.real", "{A} if 1 else 2", "FI-1 * 2", "3 * 4",
                                 "{A} +", "'x'", "[{A}]", "{A} < 2"])
def test_bad_expressions_rejected(bad):
    with pytest.raises(KpiExpressionError):
        kpi_tags(kpi(bad))


def test_validator_checks_kpis(tmp_path):
    root = tmp_path / "pack"
    shutil.copytree(PACK, root)
    plant = load_pack(root).manifest.plants[0].code
    reg = load_pack(root).registries[plant]
    tag = reg.units[0].equipment[0].tags[0]
    good = {"id": "prod", "plant": plant, "name": "Production", "category": "production", "units": "t/d",
            "expression": f"{{{tag}}} * 24"}
    (root / "kpis.yaml").write_text(yaml.safe_dump({"kpis": [good]}))
    sim = {code: {t for u in r.units for e in u.equipment for t in e.tags + [x for c in e.components
                                                                              for x in c.tags]}
           for code, r in load_pack(root).registries.items()}
    assert validate_pack(load_pack(root), sim).ok

    bad = [good,                                                                 # duplicate id
           {**good, "id": "b1", "expression": "{NOPE-1}"},                       # not a simulator tag
           {**good, "id": "b2", "expression": "{ZZZ:FI-1}"},                     # unknown plant
           {**good, "id": "b3", "expression": "open('x')"},                      # not allowed
           {**good, "id": "b4", "plant": "ZZZ"}]                                 # unknown KPI plant
    (root / "kpis.yaml").write_text(yaml.safe_dump({"kpis": [good] + bad}))
    errors = validate_pack(load_pack(root), sim).errors
    assert len(errors) == 5, errors


def test_pack_kpis_on_run_data():
    """Every pack KPI evaluates to a number on the runs' first day; production is near its design target."""
    import pandas as pd

    from shared.packs import simulator_tags_for
    from simulator_service.adapters.plantsim import ADAPTERS

    pack = load_pack(PACK)
    try:
        simulator_tags_for(pack)
    except (LookupError, FileNotFoundError):
        pytest.skip("simulator runs not found")
    values = {}
    for p in pack.manifest.plants:
        run = ADAPTERS[p.adapter].open_run(pack.run_dir(p.code))
        pts = run.points[(run.points.quality == 0) & (run.points.timestamp < run.start + pd.Timedelta(days=1))]
        values.update({(p.code, t): v for t, v in pts.groupby("tag").value.mean().items()})
    for k in pack.kpis.kpis:
        v = evaluate_kpi(k, values)
        assert math.isfinite(v), k.id
        if k.category == "production" and k.target:
            assert abs(v / k.target - 1) < 0.05, (k.id, v)


def test_plant_feeds_may_name_equipment(tmp_path):
    root = tmp_path / "pack"
    shutil.copytree(PACK, root)
    pack = load_pack(root)
    a, b = (p.code for p in pack.manifest.plants[:2]) if len(pack.manifest.plants) > 1 else (None, None)
    if a is None:
        pytest.skip("pack has one plant")
    eq_a = pack.registries[a].units[0].equipment[0].id
    eq_b = pack.registries[b].units[0].equipment[0].id
    m = yaml.safe_load((root / "pack.yaml").read_text())
    m["feeds"] = [{"from": a, "to": b, "what": "x", "from_equipment": eq_a, "to_equipment": eq_b},
                  {"from": a, "to": b, "what": "y", "to_equipment": eq_b},
                  {"from": a, "to": b, "what": "z", "from_equipment": "NOPE-1"}]
    (root / "pack.yaml").write_text(yaml.safe_dump(m))
    errors = validate_pack(load_pack(root)).errors
    assert errors == [f"pack feed 'z' refers to unknown equipment {a}:NOPE-1"], errors
