"""Adapter for ProcessSimulator units (plantsim). Covers every unit, since they share one data contract:

    <run>/historian.parquet   tag, timestamp (UTC), value (float32), quality (0 good, 1 uncertain, 2 bad)
    <run>/tags.csv            tag dictionary

Answer keys (`<run>/key/`) are never opened. The registry seed parses the unit's HMI P&ID layout
(`<unit>/app/pid.py`) as text; it does not import simulator code.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import pandas as pd

from shared.schema.nodes import TagRole
from shared.schema.timeseries import TagSpec
from simulator_service.adapters.base import RegistrySeed, RunData, SeedEquipment, SeedTag, SimulatorAdapter

ALLOWED_FILES = ("historian.parquet", "tags.csv")


def _num(v) -> float | None:
    return None if v is None or (isinstance(v, float) and math.isnan(v)) or v == "" else float(v)


def _str(v) -> str | None:
    return None if v is None or (isinstance(v, float) and math.isnan(v)) or v == "" else str(v)


class PlantSimAdapter(SimulatorAdapter):
    name = "plantsim"

    def open_run(self, run_dir: Path) -> RunData:
        run_dir = Path(run_dir)
        tags_df = pd.read_csv(run_dir / "tags.csv")
        tags = [TagSpec(tag=r.tag, description=r.description, units=str(r.units), range_lo=_num(r.range_lo),
                        range_hi=_num(r.range_hi), instrument_class=_str(r.instrument_class),
                        role=TagRole(r.role), loop=_str(r.loop), dcs_node=_str(r.dcs_node))
                for r in tags_df.itertuples(index=False)]
        pts = pd.read_parquet(run_dir / "historian.parquet", columns=["tag", "timestamp", "value", "quality"])
        pts["timestamp"] = pd.to_datetime(pts["timestamp"], utc=True)
        pts["value"] = pts["value"].astype("float64")
        pts["quality"] = pts["quality"].astype("int16")
        return RunData(source=str(run_dir.resolve()), tags=tags, points=pts,
                       start=pts["timestamp"].min().to_pydatetime(), end=pts["timestamp"].max().to_pydatetime())

    def registry_seed(self, run_dir: Path, unit_dir: Path | None = None) -> RegistrySeed:
        tags = [t.tag for t in self.open_run_tags(run_dir)]
        seed = RegistrySeed(tags=[SeedTag(tag=t) for t in tags])
        pid = Path(unit_dir) / "app" / "pid.py" if unit_dir else None
        if pid is None or not pid.exists():
            seed.notes.append("no P&ID layout found; equipment must come from documents")
            return seed
        src = pid.read_text()
        eq: dict[str, SeedEquipment] = {}
        loops = {t.split(".")[0] for t in tags if "." in t}
        # Shape helpers, public or private (e.g. vessel(x, y, "ID", "label") or _vessel(x, y, w, h, "ID", "label")).
        for m in re.finditer(r'\b_?(?:exchanger|compressor|pump|vessel|column|tank|drum)\((\d+),\s*(\d+),'
                             r'(?:\s*\d+,){0,2}\s*"([^"]+)",\s*"([^"]*)"', src):
            if re.fullmatch(r"[A-Z]{1,3}-\d{2,4}", m[3]):
                eq[m[3]] = SeedEquipment(id=m[3], label=m[4] or m[3], x=float(m[1]), y=float(m[2]))
            else:
                seed.notes.append(f"drawing shows equipment without a number: {m[3]!r} ({m[4]})")
        for m in re.finditer(r'text\((\d+),\s*(\d+),\s*"([A-Z]{1,3}-\d{2,4})\b\s*([^"]*)"', src):
            if m[3] not in eq and m[3] not in loops:      # skip annotations that name a control loop
                eq[m[3]] = SeedEquipment(id=m[3], label=m[4].strip().lower() or m[3], x=float(m[1]), y=float(m[2]))
        for m in re.finditer(r'\("([A-Z]{1,3}-\d{2,4})",\s*(\d+),\s*(\d+),\s*"[hv]",\s*"([^"]+)"', src):
            eq.setdefault(m[1], SeedEquipment(id=m[1], label=f"control valve driven by {m[4]}",
                                              x=float(m[2]), y=float(m[3])))
        seed.equipment = list(eq.values())
        pos: dict[str, tuple[float, float]] = {}
        for m in re.finditer(r'\("(?:ctl|spd|ind)",\s*"([^"]+)",\s*(\d+),\s*(\d+)', src):
            pos[m[1]] = (float(m[2]), float(m[3]))
        for st in seed.tags:
            base = st.tag.split(".")[0]
            xy = pos.get(st.tag) or pos.get(base)
            if base in eq:               # valve position tags, e.g. TV-302.POS
                st.near_equipment = base
            if xy:
                st.x, st.y = xy
                if st.near_equipment is None and seed.equipment:
                    st.near_equipment = min(seed.equipment, key=lambda e: (e.x - xy[0]) ** 2 + (e.y - xy[1]) ** 2).id
        seed.notes.append("near_equipment is the closest equipment on the HMI drawing: a guess to review")
        return seed

    def open_run_tags(self, run_dir: Path) -> list[TagSpec]:
        df = pd.read_csv(Path(run_dir) / "tags.csv")
        return [TagSpec(tag=r.tag, description=r.description, units=str(r.units), role=TagRole(r.role))
                for r in df.itertuples(index=False)]


ADAPTERS: dict[str, SimulatorAdapter] = {"plantsim": PlantSimAdapter()}
