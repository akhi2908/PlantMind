"""The models that write alerts, and the saved edits to their parameters.

Three detectors write alert records (`analytics.run.DETECTOR_OF`): baseline deviation, control-loop checks and
data-quality checks. This module describes them for the Analytics page and stores parameter edits under
`var/analytics_overrides/models.json` (or `PLANTMIND_ANALYTICS_OVERRIDES`). `analytics.config.for_pack` applies
those edits on top of the pack, for every plant, so the next analytics run uses them. The pack file is unchanged.

Explanation and failure-mode matching label alerts and open cases. They do not write the alert, so they are not
rows here.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, replace
from datetime import timedelta
from pathlib import Path
from typing import Any, get_args, get_origin

from pydantic import ValidationError

from analytics.config import AnalyticsConfig, _apply, from_settings
from shared.packs import load_pack
from shared.schema.pack import (
    BaselineSettings,
    ControlLoopSettings,
    DataQualitySettings,
    PlantAnalytics,
)

ROOT = Path(__file__).resolve().parents[1]


class SettingsError(ValueError):
    """A saved edit that the settings model rejects."""


@dataclass(frozen=True)
class ModelSpec:
    id: str
    name: str
    detects: str
    writes: str
    edge: str
    settings: type
    cfg_attr: str
    steps: tuple[str, ...]
    key: tuple[str, ...]
    groups: tuple[tuple[str, tuple[str, ...]], ...]


# (label, what the number means). Every editable field has one.
META: dict[str, tuple[str, str]] = {
    "z_on": ("On threshold (z)", "Smoothed |z| must stay above this before an episode can start."),
    "z_off": ("Clear threshold (z)", "Smoothed |z| must stay below this before the episode clears."),
    "sustain": ("Confirm after", "How long |z| must stay past the on-threshold before the alert is raised."),
    "clear_after": ("Clear after", "How long |z| must stay inside the clear-threshold before the alert clears."),
    "ewma_span": ("EWMA span", "EWMA span in grid steps. The z-score is taken on this smoothed series."),
    "step": ("Grid step", "Regular grid the checks run on."),
    "baseline": ("Known-good window", "Window at the start of the data used to learn what normal looks like."),
    "min_spread_frac": ("Spread floor", "Spread used in the z-score is at least this fraction of the tag's range."),
    "min_deviation_frac": ("Ignore smaller than", "A shift smaller than this fraction of range is never flagged."),
    "integrating_r2": ("Integrating fit", "A baseline this well fit by a straight line is treated as an inventory, and the rate is checked."),
    "rate_window": ("Rate window", "Steps over which an inventory's rate of change is taken."),
    "sat_frac": ("Limit margin", "Output within this fraction of a range limit counts as saturated."),
    "sat_sustain": ("Saturated for", "How long the output must sit at a limit, in automatic, before the alert."),
    "sat_clear": ("Off the limit for", "How long away from the limit before a saturation alert clears."),
    "osc_band": ("Error band", "Half-cycles are crossings of a band this many baseline spreads wide."),
    "osc_min_half_cycles": ("Half-cycles", "At least this many band crossings in the window, evenly spaced."),
    "osc_max_cv": ("Spacing limit", "Coefficient of variation of the half-periods must be below this."),
    "osc_window": ("Oscillation window", "Trailing window the oscillation check looks at."),
    "osc_every": ("Check every", "How often the oscillation check is evaluated."),
    "osc_sustain": ("Consecutive checks", "How many evaluations in a row must agree before the alert."),
    "track_z": ("Tracking threshold (z)", "|output − position| must rise this many baseline spreads."),
    "track_sustain": ("Tracking for", "How long the mismatch must hold before a valve-tracking alert."),
    "track_clear": ("Tracking clear", "How long back in line before a valve-tracking alert clears."),
    "track_window": ("Tracking window", "Trailing window for the mean |output − position|."),
    "track_min": ("Ignore below", "Mismatches smaller than this percent of range are ignored."),
    "outage_join": ("Join outages within", "Bad-quality samples on one node within this time are one outage."),
    "stuck_factor": ("Stuck factor", "Silence must exceed this multiple of the longest gap in the known-good window."),
    "stuck_min": ("Stuck minimum", "Silence must also last at least this long."),
    "spike_factor": ("Spike factor", "A jump larger than this times the median step in the known-good window."),
    "spike_min_frac": ("Spike minimum", "And at least this fraction of the tag's range."),
    "spike_back_frac": ("Return within", "The next sample lands within this fraction of the jump."),
    "spike_return": ("Return by", "The next sample must arrive within this time."),
    "spike_repeat": ("Repeats", "This many spikes inside the window raise an alert. Fewer are only removed from the other models."),
    "spike_window": ("Repeat window", "Window the repeated-spike count is taken over."),
}


MODELS: tuple[ModelSpec, ...] = (
    ModelSpec(
        id="baseline",
        name="Baseline deviation",
        detects=(
            "Learns the mean and spread of each measured tag over a known-good window, smooths the series with "
            "an EWMA, and raises an alert when the smoothed z-score stays beyond the on-threshold for the confirm "
            "time. It clears after the score stays inside the clear-threshold. A controlled measurement is checked "
            "as PV minus setpoint, an integrating inventory as its rate of change, and every other measurement as "
            "the value itself."
        ),
        writes="Writes a process alert on the equipment. Unexplained ones show as faults.",
        edge="baseline",
        settings=BaselineSettings,
        cfg_attr="baseline",
        steps=("step",),
        key=("z_on", "z_off", "sustain", "clear_after", "ewma_span", "baseline"),
        groups=(
            ("Thresholds", ("z_on", "z_off", "sustain", "clear_after", "ewma_span")),
            ("Learning window", ("baseline", "step", "min_spread_frac", "min_deviation_frac",
                                 "integrating_r2", "rate_window")),
        ),
    ),
    ModelSpec(
        id="control_loop",
        name="Control loop",
        detects=(
            "Three checks on controllers and valves. Saturation: the output sits near a range limit while the loop "
            "is in automatic. Oscillation: the control error, PV minus setpoint, crosses a band around zero often "
            "and evenly. Valve tracking: the valve position stops following the controller output."
        ),
        writes="Writes a control-loop alert: saturation, oscillation, or valve tracking.",
        edge="control_loop",
        settings=ControlLoopSettings,
        cfg_attr="control_loop",
        steps=("step",),
        key=("sat_frac", "sat_sustain", "osc_band", "osc_min_half_cycles", "track_z", "track_sustain"),
        groups=(
            ("Saturation", ("sat_frac", "sat_sustain", "sat_clear")),
            ("Oscillation", ("osc_band", "osc_min_half_cycles", "osc_max_cv", "osc_window", "osc_every",
                             "osc_sustain")),
            ("Valve tracking", ("track_z", "track_sustain", "track_clear", "track_window", "track_min")),
            ("Learning window", ("baseline", "step")),
        ),
    ),
    ModelSpec(
        id="data_quality",
        name="Data quality",
        detects=(
            "Outage: a bad-quality sample, joined with other bad samples on the same node. Stuck: a measurement "
            "goes silent for much longer than it ever did in the known-good window. Spike: one sample far from "
            "both neighbours that returns quickly. Spikes are removed from the other models; an alert is written "
            "only when they repeat."
        ),
        writes="Writes a data-quality alert: outage, stuck value, or repeated spikes.",
        edge="data_quality",
        settings=DataQualitySettings,
        cfg_attr="data_quality",
        steps=(),
        key=("outage_join", "stuck_factor", "stuck_min", "spike_factor", "spike_repeat", "spike_window"),
        groups=(
            ("Outage", ("outage_join",)),
            ("Stuck", ("stuck_factor", "stuck_min", "baseline")),
            ("Spike", ("spike_factor", "spike_min_frac", "spike_back_frac", "spike_return", "spike_repeat",
                       "spike_window")),
        ),
    ),
)


def pack_root() -> Path:
    p = Path(os.environ.get("PLANTMIND_PACK", "packs/ammonia_urea"))
    return p if p.is_absolute() else ROOT / p


def overrides_path() -> Path:
    p = Path(os.environ.get("PLANTMIND_ANALYTICS_OVERRIDES", "var/analytics_overrides/models.json"))
    return p if p.is_absolute() else ROOT / p


def field_kind(annotation) -> str | None:
    """'int', 'float' or 'duration' for a scalar setting; None for nested objects (left in the pack)."""
    ann = annotation
    while True:
        origin = get_origin(ann)
        if origin is None:
            break
        if getattr(origin, "__name__", "") == "Annotated" or str(origin).endswith("Annotated"):
            ann = get_args(ann)[0]
            continue
        args = [a for a in get_args(ann) if a is not type(None)]
        if len(args) == 1:
            ann = args[0]
            continue
        return None
    if ann is int:
        return "int"
    if ann is float:
        return "float"
    if ann is timedelta:
        return "duration"
    return None


def _editable(spec: ModelSpec) -> dict[str, str]:
    return {name: kind for name, f in spec.settings.model_fields.items()
            if (kind := field_kind(f.annotation))}


def _fmt_td(td: timedelta) -> str:
    sec = int(td.total_seconds())
    if sec % 86400 == 0 and sec:
        return f"{sec // 86400}d"
    if sec % 3600 == 0 and sec:
        return f"{sec // 3600}h"
    if sec % 60 == 0:
        return f"{sec // 60}min"
    return f"{sec}s"


def _present(value: Any, kind: str) -> Any:
    if kind == "duration":
        return _fmt_td(value) if isinstance(value, timedelta) else str(value)
    if kind == "int":
        return int(value)
    if kind == "float":
        return float(value)
    return value


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return abs(float(a) - float(b)) < 1e-9
    return a == b


def _validate(model, data: dict) -> Any:
    try:
        return model.model_validate(data)
    except ValidationError as e:
        bits = []
        for err in e.errors():
            loc = ".".join(str(x) for x in err["loc"]) or "value"
            bits.append(f"{loc}: {err['msg']}")
        raise SettingsError("; ".join(bits)) from None


def _pack_config() -> AnalyticsConfig:
    """Site defaults from the pack, with core defaults filling anything left unset. Not per plant."""
    pack = load_pack(pack_root())
    return from_settings(PlantAnalytics.model_validate(pack.manifest.analytics.defaults.model_dump()))


def _read() -> dict:
    path = overrides_path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        raise SettingsError(f"could not read saved analytics settings: {e}") from None
    if not isinstance(data, dict):
        raise SettingsError("saved analytics settings are not an object")
    return data


def _write(data: dict) -> None:
    data = {k: v for k, v in data.items() if isinstance(v, dict) and v}
    path = overrides_path()
    if not data:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def _spec(model_id: str) -> ModelSpec | None:
    return next((m for m in MODELS if m.id == model_id), None)


def apply_saved(cfg: AnalyticsConfig) -> AnalyticsConfig:
    """Layer saved edits onto a plant's config. Missing file leaves `cfg` unchanged."""
    data = _read()
    if not data:
        return cfg
    for spec in MODELS:
        over = data.get(spec.id)
        if not isinstance(over, dict) or not over:
            continue
        clean = {k: v for k, v in over.items() if k in _editable(spec)}
        settings = _validate(spec.settings, clean)
        updated = _apply(getattr(cfg, spec.cfg_attr), settings, steps=spec.steps)
        cfg = replace_section(cfg, spec, updated)
    return cfg


def replace_section(cfg: AnalyticsConfig, spec: ModelSpec, section) -> AnalyticsConfig:
    return replace(cfg, **{spec.cfg_attr: section})


def _methods() -> dict[str, str]:
    from analytics.run import METHODS
    return METHODS


def _view(spec: ModelSpec, pack_cfg: AnalyticsConfig, effective: AnalyticsConfig) -> dict[str, Any]:
    kinds = _editable(spec)
    parameters = []
    for group, names in spec.groups:
        for name in names:
            kind = kinds[name]
            value = _present(getattr(getattr(effective, spec.cfg_attr), name), kind)
            pack_value = _present(getattr(getattr(pack_cfg, spec.cfg_attr), name), kind)
            label, help_ = META[name]
            parameters.append({
                "name": name,
                "label": label,
                "help": help_,
                "group": group,
                "kind": kind,
                "key": name in spec.key,
                "value": value,
                "pack_value": pack_value,
                "edited": not _same(value, pack_value),
            })
    return {
        "id": spec.id,
        "name": spec.name,
        "method": _methods()[spec.id],
        "detects": spec.detects,
        "writes": spec.writes,
        "edge": spec.edge,
        "edited": any(p["edited"] for p in parameters),
        "parameters": parameters,
    }


def list_models() -> dict[str, Any]:
    pack_cfg = _pack_config()
    effective = apply_saved(pack_cfg)
    return {"models": [_view(spec, pack_cfg, effective) for spec in MODELS]}


def model_detail(model_id: str) -> dict[str, Any] | None:
    spec = _spec(model_id)
    if spec is None:
        return None
    pack_cfg = _pack_config()
    return _view(spec, pack_cfg, apply_saved(pack_cfg))


def save_model(model_id: str, fields: dict[str, Any]) -> dict[str, Any] | None:
    """Merge `fields` into the saved edits. A null or blank value drops that edit (back to the pack).
    Only values that differ from the pack are stored. Returns the model as it will be used."""
    spec = _spec(model_id)
    if spec is None:
        return None
    allowed = _editable(spec)
    unknown = sorted(k for k in fields if k not in allowed)
    if unknown:
        raise SettingsError("unknown setting: " + ", ".join(unknown))
    for k, v in fields.items():
        if isinstance(v, (dict, list)):
            raise SettingsError(f"{k}: expected a single value")
    current = _read().get(model_id, {})
    if not isinstance(current, dict):
        current = {}
    merged = {k: v for k, v in current.items() if k in allowed}
    for k, v in fields.items():
        if v is None or v == "":
            merged.pop(k, None)
        else:
            merged[k] = v
    validated = _validate(spec.settings, merged)
    pack_cfg = _pack_config()
    edited = replace_section(pack_cfg, spec, _apply(getattr(pack_cfg, spec.cfg_attr), validated, steps=spec.steps))
    dump = validated.model_dump(exclude_none=True)
    stored: dict[str, Any] = {}
    for name, kind in allowed.items():
        if name not in dump:
            continue
        value = _present(getattr(getattr(edited, spec.cfg_attr), name), kind)
        pack_value = _present(getattr(getattr(pack_cfg, spec.cfg_attr), name), kind)
        if not _same(value, pack_value):
            stored[name] = _present(dump[name], kind)
    data = _read()
    if stored:
        data[model_id] = stored
    else:
        data.pop(model_id, None)
    _write(data)
    return model_detail(model_id)


def reset_model(model_id: str) -> dict[str, Any] | None:
    """Drop every saved edit for this model. The pack values are what the next run uses."""
    if _spec(model_id) is None:
        return None
    data = _read()
    data.pop(model_id, None)
    _write(data)
    return model_detail(model_id)
