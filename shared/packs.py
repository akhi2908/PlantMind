"""Load and validate plant packs (shared contract #3). The core reads a pack only through this module.

    python -m shared.packs validate packs/ammonia_urea
"""
from __future__ import annotations

import ast
import math
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from shared.schema.pack import (EquipmentClass, FailureModesFile, GenericFailureMode, KpisFile,
                                KpiSpec, PackManifest, PlantAnalytics, PlantRegistry)

STANDARD = Path(__file__).parent / "standard"


def _yaml(path: Path):
    return yaml.safe_load(path.read_text())


def equipment_classes() -> dict[str, EquipmentClass]:
    return {c["code"]: EquipmentClass(**c) for c in _yaml(STANDARD / "equipment_classes.yaml")["equipment_classes"]}


def generic_failure_modes() -> dict[str, GenericFailureMode]:
    return {f["id"]: GenericFailureMode(**f)
            for f in _yaml(STANDARD / "failure_modes.yaml")["generic_failure_modes"]}


@dataclass
class Pack:
    root: Path
    manifest: PackManifest
    registries: dict[str, PlantRegistry]
    failure_modes: FailureModesFile
    kpis: KpisFile = field(default_factory=lambda: KpisFile(kpis=[]))

    @property
    def name(self) -> str:
        return self.manifest.name

    def run_dir(self, plant: str) -> Path:
        spec = next(p for p in self.manifest.plants if p.code == plant)
        value = os.environ.get(spec.run_env)
        if not value:
            raise LookupError(f"set {spec.run_env} to the run folder for plant {plant}")
        return Path(value)


def load_pack(root: str | Path) -> Pack:
    root = Path(root)
    manifest = PackManifest(**_yaml(root / "pack.yaml"))
    # A plant may have no registry yet while it is being onboarded; the validator reports it.
    registries = {p.code: PlantRegistry(**_yaml(f)) for p in manifest.plants
                  if (f := root / "registry" / f"{p.code}.yaml").exists()}
    fm_path = root / "failure_modes.yaml"
    fms = FailureModesFile(**_yaml(fm_path)) if fm_path.exists() else FailureModesFile(failure_modes=[])
    kpi_path = root / "kpis.yaml"
    kpis = KpisFile(**_yaml(kpi_path)) if kpi_path.exists() else KpisFile(kpis=[])
    return Pack(root, manifest, registries, fms, kpis)


# ---------- analytics settings ----------

def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def analytics_settings(pack: Pack, plant: str) -> PlantAnalytics:
    """A plant's analytics settings: the pack's `defaults` overridden field by field by its `plants` entry. Fields
    still unset (None) keep the core default."""
    a = pack.manifest.analytics
    base = a.defaults.model_dump(exclude_none=True)
    over = a.plants[plant].model_dump(exclude_none=True, exclude_unset=True) if plant in a.plants else {}
    return PlantAnalytics.model_validate(_merge(base, over))


# ---------- KPI expressions ----------

_TAG_REF = re.compile(r"\{([^{}]+)\}")
_FUNCS = {"min": min, "max": max, "abs": abs}
_ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load, ast.Call, ast.Add, ast.Sub,
            ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd)


class KpiExpressionError(ValueError):
    pass


def _compile_kpi(kpi: KpiSpec) -> tuple[ast.Expression, dict[str, tuple[str, str]]]:
    """Parse a KPI expression. Returns the AST and {placeholder: (plant, tag)}."""
    refs: dict[str, tuple[str, str]] = {}

    def sub(m: re.Match) -> str:
        plant, _, tag = m[1].strip().rpartition(":")
        name = f"_t{len(refs)}"
        refs[name] = (plant or kpi.plant, tag)
        return name

    try:
        tree = ast.parse(_TAG_REF.sub(sub, kpi.expression), mode="eval")
    except SyntaxError as e:
        raise KpiExpressionError(f"KPI {kpi.id}: cannot parse expression: {e.msg}") from None
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED):
            raise KpiExpressionError(f"KPI {kpi.id}: {type(node).__name__} is not allowed in an expression")
        if isinstance(node, ast.Name) and node.id not in refs and node.id not in _FUNCS:
            raise KpiExpressionError(f"KPI {kpi.id}: unknown name {node.id!r} (write tags in braces)")
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in _FUNCS):
            raise KpiExpressionError(f"KPI {kpi.id}: only min, max and abs may be called")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise KpiExpressionError(f"KPI {kpi.id}: only numbers may appear as constants")
    if not refs:
        raise KpiExpressionError(f"KPI {kpi.id}: expression uses no tags")
    return tree, refs


def kpi_tags(kpi: KpiSpec) -> list[tuple[str, str]]:
    """(plant, tag) pairs a KPI reads, in order of first use."""
    return list(dict.fromkeys(_compile_kpi(kpi)[1].values()))


def evaluate_kpi(kpi: KpiSpec, values: dict[tuple[str, str], float]) -> float:
    """Evaluate a KPI on one set of time-aligned values keyed by (plant, tag). NaN if a value is missing or
    the result is undefined (e.g. division by zero)."""
    tree, refs = _compile_kpi(kpi)
    env = {name: values.get(key, math.nan) for name, key in refs.items()}
    try:
        return float(eval(compile(tree, kpi.id, "eval"), {"__builtins__": {}, **_FUNCS}, env))
    except (ZeroDivisionError, OverflowError, ValueError):
        return math.nan


@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def validate_pack(pack: Pack, simulator_tags: dict[str, set[str]] | None = None) -> ValidationReport:
    """Checks the registry and failure modes. With `simulator_tags` ({plant: tag names}), also checks that
    every simulator tag is assigned to exactly one piece of equipment or component, and no others appear."""
    rep = ValidationReport()
    classes, generics = equipment_classes(), generic_failure_modes()
    codes = [p.code for p in pack.manifest.plants]
    if len(set(codes)) != len(codes):
        rep.errors.append("duplicate plant codes in pack.yaml")
    for c in codes:
        if c not in pack.registries:
            rep.errors.append(f"plant {c} has no registry (registry/{c}.yaml)")
    for feed in pack.manifest.feeds:
        for c in (feed.from_plant, feed.to_plant):
            if c not in codes:
                rep.errors.append(f"pack feed refers to unknown plant {c}")
    equipment_by_plant: dict[str, set[str]] = {}
    tags_by_plant: dict[str, set[str]] = {}
    for code, reg in pack.registries.items():
        if reg.plant != code:
            rep.errors.append(f"registry/{code}.yaml says plant {reg.plant}")
        seen_units, seen_eq, tag_owner = set(), set(), {}
        for unit in reg.units:
            if unit.id in seen_units:
                rep.errors.append(f"{code}: duplicate unit {unit.id}")
            seen_units.add(unit.id)
            for eq in unit.equipment:
                if eq.id in seen_eq:
                    rep.errors.append(f"{code}: duplicate equipment {eq.id}")
                seen_eq.add(eq.id)
                if eq.equipment_class not in classes:
                    rep.errors.append(f"{code}: {eq.id} has unknown class {eq.equipment_class}")
                owners = [(eq.id, eq.tags)] + [(f"{eq.id}/{c.id}", c.tags) for c in eq.components]
                if len({c.id for c in eq.components}) != len(eq.components):
                    rep.errors.append(f"{code}: {eq.id} has duplicate component ids")
                for owner, tags in owners:
                    for t in tags:
                        if t in tag_owner:
                            rep.errors.append(f"{code}: tag {t} on both {tag_owner[t]} and {owner}")
                        tag_owner[t] = owner
                for item in (eq, *eq.components):
                    if item.confidence is not None and item.confidence < 1:
                        rep.warnings.append(f"{code}: {eq.id} still carries an onboarding confidence; review it")
        for f in reg.feeds:
            for e in (f.from_eq, f.to_eq):
                if e not in seen_eq:
                    rep.errors.append(f"{code}: feed refers to unknown equipment {e}")
        equipment_by_plant[code] = seen_eq
        tags_by_plant[code] = set(tag_owner)
        if simulator_tags is not None:
            sim = simulator_tags.get(code, set())
            for t in sorted(sim - tag_owner.keys()):
                rep.errors.append(f"{code}: simulator tag {t} is not assigned to any equipment")
            for t in sorted(tag_owner.keys() - sim):
                rep.errors.append(f"{code}: registry tag {t} is not produced by the simulator")
    for feed in pack.manifest.feeds:
        for plant, eq in ((feed.from_plant, feed.from_equipment), (feed.to_plant, feed.to_equipment)):
            if eq is not None and plant in equipment_by_plant and eq not in equipment_by_plant[plant]:
                rep.errors.append(f"pack feed {feed.what!r} refers to unknown equipment {plant}:{eq}")
    seen_fm = set()
    for fm in pack.failure_modes.failure_modes:
        if (fm.plant, fm.id) in seen_fm:
            rep.errors.append(f"duplicate failure mode {fm.plant}:{fm.id}")
        seen_fm.add((fm.plant, fm.id))
        if fm.plant not in equipment_by_plant:
            rep.errors.append(f"failure mode {fm.id}: unknown plant {fm.plant}")
            continue
        if fm.generic and fm.generic not in generics:
            rep.errors.append(f"failure mode {fm.id}: unknown generic failure mode {fm.generic}")
        for e in fm.equipment:
            if e not in equipment_by_plant[fm.plant]:
                rep.errors.append(f"failure mode {fm.id}: unknown equipment {e}")
        if simulator_tags is not None:
            for term in fm.signature:
                if term.tag not in simulator_tags.get(fm.plant, set()):
                    rep.errors.append(f"failure mode {fm.id}: signature tag {term.tag} is not a simulator tag")
    seen_kpi = set()
    for kpi in pack.kpis.kpis:
        if kpi.id in seen_kpi:
            rep.errors.append(f"duplicate KPI {kpi.id}")
        seen_kpi.add(kpi.id)
        if kpi.plant not in equipment_by_plant:
            rep.errors.append(f"KPI {kpi.id}: unknown plant {kpi.plant}")
            continue
        try:
            refs = kpi_tags(kpi)
        except KpiExpressionError as e:
            rep.errors.append(str(e))
            continue
        for plant, tag in refs:
            if plant not in equipment_by_plant:
                rep.errors.append(f"KPI {kpi.id}: unknown plant {plant} in {{{plant}:{tag}}}")
            elif simulator_tags is not None and tag not in simulator_tags.get(plant, set()):
                rep.errors.append(f"KPI {kpi.id}: tag {plant}:{tag} is not a simulator tag")
    _validate_analytics(pack, codes, tags_by_plant, simulator_tags, rep)
    for p in pack.manifest.plants:
        for t in p.not_settable:
            if p.code in tags_by_plant and t not in tags_by_plant[p.code]:
                rep.errors.append(f"plant {p.code}: not_settable tag {t} is not in its registry")
    return rep


def _validate_analytics(pack, codes, tags_by_plant, simulator_tags, rep) -> None:
    a = pack.manifest.analytics
    for code, settings in a.plants.items():
        if code not in codes:
            rep.warnings.append(f"analytics: settings for plant {code}, which the pack does not list")
            continue
        seen = set()
        for st in settings.operating_states:
            if st.id in seen:
                rep.errors.append(f"analytics: {code}: duplicate operating state {st.id}")
            seen.add(st.id)
            for t in (st.when.tag, *st.explains):
                if code in tags_by_plant and t not in tags_by_plant[code]:
                    rep.errors.append(f"analytics: {code}: operating state {st.id} names unknown tag {t}")
                elif simulator_tags is not None and t not in simulator_tags.get(code, set()):
                    rep.errors.append(f"analytics: {code}: operating state {st.id}: {t} is not a simulator tag")


def simulator_tags_for(pack: Pack) -> dict[str, set[str]]:
    """Tag names each plant's simulator run produces (via its adapter)."""
    from simulator_service.adapters.plantsim import ADAPTERS
    return {p.code: {t.tag for t in ADAPTERS[p.adapter].open_run_tags(pack.run_dir(p.code))}
            for p in pack.manifest.plants}


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "validate":
        sys.exit("usage: python -m shared.packs validate <pack folder>")
    p = load_pack(sys.argv[2])
    report = validate_pack(p, simulator_tags_for(p))
    for w in report.warnings:
        print("warning:", w)
    for e in report.errors:
        print("error:", e)
    print("OK" if report.ok else f"{len(report.errors)} error(s)")
    sys.exit(0 if report.ok else 1)
