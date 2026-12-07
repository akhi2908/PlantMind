"""The pack against the simulator releases it pins (pack.yaml `simulator:`), using the committed tags.csv snapshots.
Runs in CI without the simulator. A second, local test checks the real runs still match the snapshot."""
import os
from pathlib import Path

import pandas as pd
import pytest

from shared.packs import load_pack, validate_pack

from .conftest import PACK, ROOT

SNAPSHOTS = ROOT / "tests" / "fixtures" / "simulator"
# Columns the plantsim adapter reads from tags.csv.
ADAPTER_COLUMNS = {"tag", "description", "units", "range_lo", "range_hi", "instrument_class", "role", "loop",
                   "dcs_node"}


def _pack():
    p = load_pack(PACK)
    assert p.manifest.simulator, "pack.yaml has no simulator: section"
    return p


def _snapshot(release: str) -> pd.DataFrame:
    f = SNAPSHOTS / release / "tags.csv"
    assert f.exists(), f"no snapshot for {release} at {f.relative_to(ROOT)}"
    return pd.read_csv(f)


def test_every_plant_is_pinned():
    p = _pack()
    assert set(p.manifest.simulator.plants) == {pl.code for pl in p.manifest.plants}


def test_snapshots_have_adapter_columns():
    for release in _pack().manifest.simulator.plants.values():
        missing = ADAPTER_COLUMNS - set(_snapshot(release).columns)
        assert not missing, f"{release}: tags.csv lacks {sorted(missing)}"


def test_pack_matches_pinned_tags():
    """Every registry, failure-mode and KPI tag is in the snapshot, and every snapshot tag is owned in the registry."""
    p = _pack()
    tags = {code: set(_snapshot(rel)["tag"]) for code, rel in p.manifest.simulator.plants.items()}
    report = validate_pack(p, tags)
    assert report.ok, "\n".join(report.errors)


@pytest.mark.parametrize("code", ["AMM", "UREA"])
def test_real_run_matches_snapshot(code):
    """Local only: the run folder's tags.csv equals the pinned snapshot (skipped when the runs are absent)."""
    p = _pack()
    spec = next(pl for pl in p.manifest.plants if pl.code == code)
    run = os.environ.get(spec.run_env)
    if not run or not (Path(run) / "tags.csv").exists():
        pytest.skip(f"{spec.run_env} not set or run absent")
    real = pd.read_csv(Path(run) / "tags.csv")
    snap = _snapshot(p.manifest.simulator.plants[code])
    pd.testing.assert_frame_equal(real.reset_index(drop=True), snap.reset_index(drop=True))
