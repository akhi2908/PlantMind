"""Failure-mode matching: compare abnormal tags (with direction) against pack failure-mode signatures.

Score of a failure mode = (sum of weights of signature tags abnormal in the expected direction
                           - sum of weights of signature tags abnormal in the opposite direction)
                          / sum of all signature weights, clipped to [0, 1].
It is reported as the confidence of the suggestion.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Signature:
    failure_mode_id: str
    terms: tuple[tuple[str, str, float], ...]     # (tag node id, direction, weight)


@dataclass(frozen=True)
class Match:
    failure_mode_id: str
    score: float
    matched: tuple[str, ...]


def score(sig: Signature, abnormal: dict[str, str]) -> Match:
    """abnormal: {tag node id: 'up' | 'down'}."""
    total = sum(w for _, _, w in sig.terms) or 1.0
    good = bad = 0.0
    matched = []
    for tag, direction, w in sig.terms:
        seen = abnormal.get(tag)
        if seen is None:
            continue
        if direction == "oscillating" or seen == direction:
            good += w
            matched.append(tag)
        else:
            bad += w
    return Match(sig.failure_mode_id, max(0.0, min(1.0, (good - bad) / total)), tuple(matched))


def best_matches(signatures: list[Signature], abnormal: dict[str, str], limit: int = 3) -> list[Match]:
    ms = [m for m in (score(s, abnormal) for s in signatures) if m.score > 0]
    return sorted(ms, key=lambda m: -m.score)[:limit]
