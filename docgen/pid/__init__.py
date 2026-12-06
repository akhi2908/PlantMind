"""P&ID as structured data (equipment, lines, instruments, control loops) from the adapter's registry seed plus the
pack registry, rendered to SVG and described in Markdown for search. No LLM."""
from __future__ import annotations

import html
from collections import defaultdict

from shared.packs import equipment_classes
from simulator_service.adapters.plantsim import ADAPTERS

from docgen.context import PlantFacts

SYMBOL = 70


def build(f: PlantFacts) -> dict:
    spec = next(p for p in f.dg.pack.manifest.plants if p.code == f.plant)
    seed = ADAPTERS[spec.adapter].registry_seed(f.dg.pack.run_dir(f.plant), f.dg.unit_dir(f.plant))
    eq_pos = {e.id: (e.x, e.y) for e in seed.equipment if e.x is not None}
    tag_pos = {t.tag: (t.x, t.y) for t in seed.tags if t.x is not None}

    # Equipment the drawing doesn't place goes near the centre of the equipment it connects to, at the first
    # spot clear of placed equipment (symbol and label) and instrument bubbles.
    def clear(x: float, y: float) -> bool:
        return (all(abs(x - ex) > 230 or abs(y - ey) > 170 for ex, ey in eq_pos.values())
                and all(abs(x - tx) > 90 or abs(y - ty) > 90 for tx, ty in tag_pos.values()))

    for eid in [e for e in f.equipment if e not in eq_pos]:
        nb = [eq_pos[o] for x in f.registry.feeds for a, o in ((x.from_eq, x.to_eq), (x.to_eq, x.from_eq))
              if a == eid and o in eq_pos]
        if nb:
            cx, cy = sum(p[0] for p in nb) / len(nb), sum(p[1] for p in nb) / len(nb)
            spots = [(cx + dx, cy + dy) for r in range(1, 8) for dx, dy in
                     ((0, 170 * r), (230 * r, 0), (-230 * r, 0), (0, -170 * r), (230 * r, 170 * r),
                      (-230 * r, 170 * r))]
            eq_pos[eid] = next((xy for xy in spots if clear(*xy)), spots[0])
    owner: dict[str, str] = {}
    equipment = []
    for i, (eid, (unit, e)) in enumerate(f.equipment.items()):
        x, y = eq_pos.get(eid, (150 + 200 * (i % 8), 1100 + 160 * (i // 8)))
        equipment.append({"id": eid, "name": e.name, "class": e.equipment_class, "unit": unit.id, "x": x, "y": y,
                          "components": [c.name for c in e.components]})
        for oid, t in f.all_tags_of(e):
            owner[t] = eid
    pos = {e["id"]: (e["x"], e["y"]) for e in equipment}

    groups: dict[str, list[str]] = defaultdict(list)
    for t, s in f.tags.items():
        groups[s.loop or t.split(".")[0]].append(t)
    instruments, loops = [], []
    for name, tags in groups.items():
        owners = sorted({owner[t] for t in tags if t in owner})
        xy = next((tag_pos[t] for t in tags if t in tag_pos), None)
        if xy is None and owners:
            ox, oy = pos[owners[0]]
            xy = (ox + 55, oy - 55)
        instruments.append({"id": name, "tags": sorted(tags), "on": owners, "x": xy[0] if xy else None,
                            "y": xy[1] if xy else None, "readback": name in pos,
                            "description": f.tags[next((t for t in tags if f.tags[t].role.value in ("PV", "IND")),
                                                       sorted(tags)[0])].description})
        op = next((t for t in tags if f.tags[t].role.value == "OP"), None)
        pv = next((t for t in tags if f.tags[t].role.value == "PV"), None)
        if op and op in owner:
            loops.append({"loop": name, "measured": pv, "final_element": owner[op]})
    lines = [{"from": x.from_eq, "to": x.to_eq} for x in f.registry.feeds]
    cfg = f.dg.config.plants[f.plant]
    return {"drawing": cfg.drawing_number, "plant": f.plant, "plant_name": f.plant_name, "equipment": equipment,
            "lines": lines, "instruments": instruments, "loops": loops}


# ---------------------------------------------------------------- SVG

def _symbol(e: dict) -> str:
    x, y, c, h = e["x"], e["y"], e["class"], SYMBOL / 2
    if c == "compressor":
        return f'<polygon points="{x-h},{y-h} {x+h},{y-h*0.5} {x+h},{y+h*0.5} {x-h},{y+h}" class="eq"/>'
    if c == "heat_exchanger":
        return (f'<circle cx="{x}" cy="{y}" r="{h}" class="eq"/>'
                f'<polyline points="{x-h},{y} {x-h/3},{y-h/2} {x+h/3},{y+h/2} {x+h},{y}" class="eqi"/>')
    if c == "control_valve":
        s = h * 0.45
        return (f'<polygon points="{x-s},{y-s} {x+s},{y+s} {x+s},{y-s} {x-s},{y+s}" class="eq"/>'
                f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-s*1.8}" class="eqi"/>'
                f'<path d="M{x-s},{y-s*1.8} A{s},{s} 0 0 1 {x+s},{y-s*1.8} Z" class="eq"/>')
    if c == "pump":
        r = h * 0.8
        return (f'<circle cx="{x}" cy="{y}" r="{r}" class="eq"/>'
                f'<polygon points="{x-r*0.5},{y-r*0.6} {x+r*0.7},{y} {x-r*0.5},{y+r*0.6}" class="eqi"/>')
    if c in ("reactor", "column"):
        return f'<rect x="{x-h*0.8}" y="{y-h*2.2}" width="{h*1.6}" height="{h*4.4}" rx="{h*0.7}" class="eq"/>'
    if c in ("vessel", "storage_tank"):
        return f'<rect x="{x-h*0.7}" y="{y-h*1.4}" width="{h*1.4}" height="{h*2.8}" rx="{h*0.6}" class="eq"/>'
    return f'<rect x="{x-h}" y="{y-h*0.7}" width="{2*h}" height="{h*1.4}" class="eq"/>'


def render_svg(p: dict, revision: str, date: str, company: str) -> str:
    pos = {e["id"]: (e["x"], e["y"]) for e in p["equipment"]}
    xs = [x for x, _ in pos.values()] + [i["x"] for i in p["instruments"] if i["x"] is not None]
    ys = [y for _, y in pos.values()] + [i["y"] for i in p["instruments"] if i["y"] is not None]
    x0, y0, x1, y1 = min(xs) - 140, min(ys) - 140, max(xs) + 160, max(ys) + 140
    w, hgt = x1 - x0, y1 - y0 + 130
    e = html.escape
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {hgt}" width="{w}" height="{hgt}" '
         f'font-family="Helvetica, Arial, sans-serif">',
         "<style>.eq{fill:#fff;stroke:#111;stroke-width:2.5}.eqi{fill:none;stroke:#111;stroke-width:1.5}"
         ".ln{fill:none;stroke:#111;stroke-width:2;marker-end:url(#arr)}.sig{fill:none;stroke:#555;stroke-width:1.2;"
         "stroke-dasharray:6 4}.bub{fill:#fff;stroke:#111;stroke-width:1.5}.t{font-size:13px}.tb{font-size:12px;"
         "font-weight:bold}.lab{font-size:15px;font-weight:bold}.sub{font-size:11px;fill:#333}</style>",
         '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
         'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker></defs>',
         f'<rect x="{x0}" y="{y0}" width="{w}" height="{hgt}" fill="#fff"/>']
    for ln in p["lines"]:
        (ax, ay), (bx, by) = pos[ln["from"]], pos[ln["to"]]
        mx = (ax + bx) / 2
        s.append(f'<path d="M{ax},{ay} L{mx},{ay} L{mx},{by} L{bx},{by}" class="ln"/>')
    for lp in p["loops"]:
        ins = next(i for i in p["instruments"] if i["id"] == lp["loop"])
        if ins["x"] is not None:
            vx, vy = pos[lp["final_element"]]
            s.append(f'<line x1="{ins["x"]}" y1="{ins["y"]}" x2="{vx}" y2="{vy - 25}" class="sig"/>')
    for eq in p["equipment"]:
        s.append(_symbol(eq))
        if eq["class"] == "control_valve":       # label to the right: controller bubbles sit below valves
            lx, ly, anchor = eq["x"] + 30, eq["y"] + 2, "start"
        else:
            tall = eq["class"] in ("reactor", "column")
            lx, anchor = eq["x"], "middle"
            ly = eq["y"] - SYMBOL * 1.25 - 22 if tall else eq["y"] + SYMBOL * (1.75 if eq["class"] == "vessel" else 1.25)
        s.append(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" class="lab">{e(eq["id"])}</text>')
        s.append(f'<text x="{lx}" y="{ly + 15}" text-anchor="{anchor}" class="sub">{e(eq["name"])}</text>')
    for ins in p["instruments"]:
        if ins["x"] is None or ins["readback"]:
            continue
        letters, _, num = ins["id"].partition("-")
        x, y = ins["x"], ins["y"]
        s.append(f'<circle cx="{x}" cy="{y}" r="22" class="bub"/>'
                 f'<line x1="{x-22}" y1="{y}" x2="{x+22}" y2="{y}" class="eqi"/>'
                 f'<text x="{x}" y="{y-5}" text-anchor="middle" class="tb">{e(letters)}</text>'
                 f'<text x="{x}" y="{y+15}" text-anchor="middle" class="t">{e(num)}</text>')
    tx, ty = x1 - 520, y1 + 10
    s.append(f'<rect x="{tx}" y="{ty}" width="510" height="110" class="eqi"/>'
             f'<text x="{tx+12}" y="{ty+26}" class="lab">{e(company)}</text>'
             f'<text x="{tx+12}" y="{ty+50}" class="t">{e(p["plant_name"])}: piping and instrumentation diagram</text>'
             f'<text x="{tx+12}" y="{ty+74}" class="t">Drawing {e(p["drawing"])}   Rev {e(revision)}   {e(date)}</text>'
             f'<text x="{tx+12}" y="{ty+96}" class="sub">Instrument bubbles: loop or indicator number; '
             f'dashed: control signal</text>')
    s.append("</svg>")
    return "\n".join(s)


def describe_markdown(p: dict, f: PlantFacts) -> str:
    """Searchable text version of the drawing: equipment, line and instrument lists."""
    classes = equipment_classes()
    out = ["## 1. Equipment list", "", "| Equipment | Description | Class | Unit |", "|---|---|---|---|"]
    units = {u.id: u.name for u in f.registry.units}
    out += [f"| {e['id']} | {e['name']} | {classes[e['class']].name} | {units[e['unit']]} |" for e in p["equipment"]]
    out += ["", "## 2. Line list (process flow)", "", "| Line | From | To |", "|---|---|---|"]
    names = {e["id"]: e["name"] for e in p["equipment"]}
    out += [f"| {p['drawing']}-L{i + 1:02d} | {ln['from']} {names[ln['from']]} | {ln['to']} {names[ln['to']]} |"
            for i, ln in enumerate(p["lines"])]
    out += ["", "## 3. Control loops", "", "| Loop | Measured variable | Final control element |", "|---|---|---|"]
    out += [f"| {lp['loop']} | {lp['measured'] or '-'} | {lp['final_element']} {names[lp['final_element']]} |"
            for lp in p["loops"]]
    out += ["", "## 4. Instrument list", "", "| Instrument | Tags | Service | Located on |", "|---|---|---|---|"]
    out += [f"| {i['id']} | {', '.join(i['tags'])} | {i['description']} | {', '.join(i['on'])} |"
            for i in p["instruments"]]
    return "\n".join(out) + "\n"
