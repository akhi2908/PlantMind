// Asset hierarchy from the plant view: site contains plants, then units, equipment,
// components and tags. Tags are attributes (current value included). No second model.

import { localId } from "./attention";
import type { Equipment, PlantView, Tag } from "./types";

export type Level = "site" | "plant" | "unit" | "equipment" | "component" | "tag";

export type HierNode = {
  id: string;
  level: Level;
  label: string;
  code: string | null;
  parentId: string | null;
  equipmentId: string | null;
  status: string | null;
  equipment: Equipment | null;
  tag: Tag | null;
  children: HierNode[];
};

const WORST = ["fault", "control_loop", "upstream", "operator", "data_quality", "ok"];

function worst(statuses: string[]): string | null {
  const ranked = statuses.filter((s) => WORST.includes(s));
  if (!ranked.length) return null;
  return ranked.sort((a, b) => WORST.indexOf(a) - WORST.indexOf(b))[0];
}

function tagNode(tag: Tag, parentId: string, equipmentId: string): HierNode {
  return {
    id: tag.id,
    level: "tag",
    label: tag.description || tag.tag,
    code: tag.tag,
    parentId,
    equipmentId,
    status: tag.quality ? "data_quality" : null,
    equipment: null,
    tag,
    children: [],
  };
}

function equipmentNode(eq: Equipment, parentId: string): HierNode {
  const compTagIds = new Set(eq.components.flatMap((c) => (c.tags ?? []).map((t) => t.id)));
  const components: HierNode[] = eq.components.map((c) => ({
    id: c.id,
    level: "component" as const,
    label: c.label,
    code: localId(c.id),
    parentId: eq.id,
    equipmentId: eq.id,
    status: null,
    equipment: null,
    tag: null,
    children: (c.tags ?? []).map((t) => tagNode(t, c.id, eq.id)),
  }));
  const direct = eq.tags.filter((t) => !compTagIds.has(t.id)).map((t) => tagNode(t, eq.id, eq.id));
  return {
    id: eq.id,
    level: "equipment",
    label: eq.label,
    code: localId(eq.id),
    parentId,
    equipmentId: eq.id,
    status: eq.status,
    equipment: eq,
    tag: null,
    children: [...components, ...direct],
  };
}

export function buildHierarchy(view: PlantView): HierNode[] {
  const byId = new Map(view.plants.map((p) => [p.id, p]));
  const claimed = new Set<string>();
  const plantNode = (p: PlantView["plants"][number], parentId: string | null): HierNode => {
    const units = p.units.map((u) => {
      const equipment = u.equipment.map((e) => equipmentNode(e, u.id));
      return {
        id: u.id,
        level: "unit" as const,
        label: u.label,
        code: null,
        parentId: p.id,
        equipmentId: null,
        status: worst(equipment.map((e) => e.status).filter((s): s is string => !!s)),
        equipment: null,
        tag: null,
        children: equipment,
      };
    });
    return {
      id: p.id,
      level: "plant",
      label: p.label,
      code: p.code,
      parentId,
      equipmentId: null,
      status: worst(units.map((u) => u.status).filter((s): s is string => !!s)),
      equipment: null,
      tag: null,
      children: units,
    };
  };

  const roots: HierNode[] = [];
  for (const site of view.sites ?? []) {
    const plants = site.plant_ids.map((id) => byId.get(id)).filter((p): p is PlantView["plants"][number] => !!p);
    plants.forEach((p) => claimed.add(p.id));
    const children = plants.map((p) => plantNode(p, site.id));
    roots.push({
      id: site.id,
      level: "site",
      label: site.label,
      code: site.location,
      parentId: null,
      equipmentId: null,
      status: worst(children.map((c) => c.status).filter((s): s is string => !!s)),
      equipment: null,
      tag: null,
      children,
    });
  }
  for (const p of view.plants) if (!claimed.has(p.id)) roots.push(plantNode(p, null));
  return roots;
}

export function findNode(roots: HierNode[], id: string | null | undefined): HierNode | null {
  if (!id) return null;
  const walk = (nodes: HierNode[]): HierNode | null => {
    for (const n of nodes) {
      if (n.id === id) return n;
      const hit = walk(n.children);
      if (hit) return hit;
    }
    return null;
  };
  return walk(roots);
}

export function pathOf(roots: HierNode[], id: string | null | undefined): HierNode[] {
  if (!id) return [];
  const walk = (nodes: HierNode[], acc: HierNode[]): HierNode[] | null => {
    for (const n of nodes) {
      const next = [...acc, n];
      if (n.id === id) return next;
      const hit = walk(n.children, next);
      if (hit) return hit;
    }
    return null;
  };
  return walk(roots, []) ?? [];
}

/** Equipment boxes the canvas should keep when this element is selected. */
export function focusEquipment(node: HierNode | null): Set<string> | null {
  if (!node) return null;
  const ids = new Set<string>();
  const visit = (n: HierNode) => {
    if (n.level === "equipment") ids.add(n.id);
    else if (n.equipmentId && (n.level === "tag" || n.level === "component")) ids.add(n.equipmentId);
    n.children.forEach(visit);
  };
  visit(node);
  if (ids.size === 0 && node.equipmentId) ids.add(node.equipmentId);
  return ids;
}

export function filterTree(roots: HierNode[], query: string): HierNode[] {
  const s = query.trim().toLowerCase();
  if (!s) return roots;
  const keep = (n: HierNode): HierNode | null => {
    const self = `${n.label} ${n.code ?? ""} ${n.id}`.toLowerCase().includes(s);
    if (self) return n;
    const children = n.children.map(keep).filter((c): c is HierNode => c != null);
    if (!children.length) return null;
    return { ...n, children };
  };
  return roots.map(keep).filter((n): n is HierNode => n != null);
}
