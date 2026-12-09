"""Load a validated pack's registry and failure modes into the graph (shared records, no session).

    python -m knowledge.ingest.registry packs/ammonia_urea
"""
from __future__ import annotations

import sys

from knowledge.graph import Graph
from shared.packs import Pack, generic_failure_modes, load_pack, simulator_tags_for, validate_pack
from shared.provenance import from_pack
from shared.schema import Edge, EdgeType, Node, NodeType, make_id, series_key, tag_id
from shared.schema.timeseries import TagSpec

N = NodeType


def ingest_pack(graph: Graph, pack: Pack, tag_specs: dict[str, dict[str, TagSpec]]) -> dict[str, int]:
    """tag_specs: {plant: {tag: TagSpec}} from the simulator adapter (descriptions, units, ranges)."""
    report = validate_pack(pack, {p: set(t) for p, t in tag_specs.items()})
    if not report.ok:
        raise ValueError("pack does not validate:\n" + "\n".join(report.errors))
    prov = from_pack(pack.name)
    counts = {"nodes": 0, "edges": 0}

    def node(nid: str, t: NodeType, **props) -> str:
        graph.upsert_node(Node(id=nid, type=t, props=props, provenance=prov))
        counts["nodes"] += 1
        return nid

    def edge(src: str, dst: str, t: EdgeType, **props) -> None:
        graph.add_edge(Edge(src=src, dst=dst, type=t, props=props, provenance=prov))
        counts["edges"] += 1

    site = pack.manifest.site
    site_id = node(make_id(N.SITE, site.id), N.SITE, name=site.name, location=site.location)
    for p in pack.manifest.plants:
        plant_id = node(make_id(N.PLANT, p.code), N.PLANT, name=p.name, code=p.code)
        edge(site_id, plant_id, EdgeType.CONTAINS)
    for f in pack.manifest.feeds:
        edge(make_id(N.PLANT, f.from_plant), make_id(N.PLANT, f.to_plant), EdgeType.FEEDS, what=f.what)

    fixed = {p.code: set(p.not_settable) for p in pack.manifest.plants}
    for code, reg in pack.registries.items():
        specs = tag_specs[code]

        def tag_node(owner_id: str, t: str) -> None:
            s = specs[t]
            tid = node(tag_id(code, t), N.TAG, description=s.description, units=s.units, range_lo=s.range_lo,
                       range_hi=s.range_hi, role=s.role, instrument_class=s.instrument_class, loop=s.loop,
                       dcs_node=s.dcs_node, series_key=series_key(code, t),
                       attributes={"settable": False} if t in fixed.get(code, ()) else {})
            edge(owner_id, tid, EdgeType.HAS_TAG)

        for unit in reg.units:
            unit_id = node(make_id(N.UNIT, unit.id, code), N.UNIT, name=unit.name, function=unit.function)
            edge(make_id(N.PLANT, code), unit_id, EdgeType.CONTAINS)
            for eq in unit.equipment:
                eq_id = node(make_id(N.EQUIPMENT, eq.id, code), N.EQUIPMENT, name=eq.name,
                             equipment_class=eq.equipment_class, criticality=eq.criticality,
                             install_date=eq.install_date.isoformat() if eq.install_date else None)
                edge(unit_id, eq_id, EdgeType.CONTAINS)
                for t in eq.tags:
                    tag_node(eq_id, t)
                for c in eq.components:
                    comp_id = node(make_id(N.COMPONENT, f"{eq.id}/{c.id}", code), N.COMPONENT, name=c.name,
                                   component_type=c.type)
                    edge(eq_id, comp_id, EdgeType.CONTAINS)
                    for t in c.tags:
                        tag_node(comp_id, t)
        for f in reg.feeds:
            edge(make_id(N.EQUIPMENT, f.from_eq, code), make_id(N.EQUIPMENT, f.to_eq, code), EdgeType.FEEDS)

    generics = generic_failure_modes()
    for fm in pack.failure_modes.failure_modes:
        g = generics.get(fm.generic) if fm.generic else None
        fm_id = node(make_id(N.FAILURE_MODE, fm.id, fm.plant), N.FAILURE_MODE, name=fm.name,
                     description=fm.description, severity=fm.severity,
                     equipment_classes=g.equipment_classes if g else [], symptoms=fm.symptoms,
                     typical_causes=fm.typical_causes, attributes={"generic": fm.generic} if fm.generic else {})
        for e in fm.equipment:
            edge(fm_id, make_id(N.EQUIPMENT, e, fm.plant), EdgeType.AFFECTS)
        for term in fm.signature:
            edge(fm_id, tag_id(fm.plant, term.tag), EdgeType.INDICATED_BY, direction=term.direction.value,
                 weight=term.weight)
    return counts


def main() -> None:
    from knowledge.graph import PostgresGraph
    from shared.db import connect, migrate
    from simulator_service.adapters.plantsim import ADAPTERS

    pack = load_pack(sys.argv[1])
    specs = {p.code: {t.tag: t for t in ADAPTERS[p.adapter].open_run(pack.run_dir(p.code)).tags}
             for p in pack.manifest.plants}
    with connect() as conn:
        migrate(conn)
        print(ingest_pack(PostgresGraph(conn), pack, specs))


if __name__ == "__main__":
    main()
