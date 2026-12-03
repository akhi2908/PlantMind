from datetime import timedelta

import numpy as np
import pandas as pd
import pytest

from analytics.detectors.baseline import BaselineConfig, episodes, zscores
from analytics.matching import Signature, best_matches, score


def _wide(days=10, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2026-01-05", periods=days * 144, freq="10min", tz="UTC")
    a = 50 + rng.normal(0, 0.5, len(idx))
    a[6 * 144:] += np.linspace(0, 20, len(idx) - 6 * 144)      # slow drift from day 6
    b = 20 + rng.normal(0, 0.2, len(idx))
    return pd.DataFrame({"P:A": a, "P:B": b}, index=idx)


def test_detects_drift_and_not_noise():
    cfg = BaselineConfig()
    eps = episodes(zscores(_wide(), {"P:A": 100, "P:B": 100}, cfg), cfg)
    assert [e.series_key for e in eps] == ["P:A"]
    assert eps[0].direction == "up"
    assert eps[0].start > pd.Timestamp("2026-01-11", tz="UTC")


@pytest.mark.parametrize("cut_day", [6.5, 7.2, 8.0])
def test_detector_is_causal(cut_day):
    """Episodes started before a cut are identical whether or not later data exists."""
    cfg = BaselineConfig()
    full = _wide()
    cut = full.index[0] + timedelta(days=cut_day)
    spans = {"P:A": 100, "P:B": 100}
    e_full = [(e.series_key, e.start, e.direction) for e in episodes(zscores(full, spans, cfg), cfg) if e.start <= cut]
    e_cut = [(e.series_key, e.start, e.direction)
             for e in episodes(zscores(full[full.index <= cut], spans, cfg), cfg)]
    assert e_full == e_cut


def test_matching():
    sig = Signature("fm:x", (("tag:P:A", "up", 1.0), ("tag:P:B", "up", 1.0), ("tag:P:C", "down", 2.0)))
    assert score(sig, {"tag:P:A": "up", "tag:P:B": "up"}).score == pytest.approx(0.5)
    assert score(sig, {"tag:P:A": "up", "tag:P:C": "up"}).score == 0.0      # opposite direction penalised
    assert best_matches([sig], {"tag:P:Z": "up"}) == []
