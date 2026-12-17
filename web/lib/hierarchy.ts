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

const OPEN_CASE = new Set(["open", "investigating"]);
const OPEN_ORDER = new Set(["approved", "in_progress"]);

export type WorkScope = { ids: Set<string>; plants: Set<string> };

/** Ids and plant codes under this element, including the element itself. */
export function workScope(node: HierNode): WorkScope {
  const ids = new Set<string>();
  const plants = new Set<string>();
  const visit = (n: HierNode) => {
    ids.add(n.id);
    if (n.equipmentId) ids.add(n.equipmentId);
    if (n.level === "plant" && n.code) plants.add(n.code);
    n.children.forEach(visit);
  };
  visit(node);
  return { ids, plants };
}

export function caseInScope(
  item: { status: string; plant: string | null; equipment: { id: string }[] },
  scope: WorkScope,
): boolean {
  if (!OPEN_CASE.has(item.status)) return false;
  return caseTouchesScope(item, scope);
}

/** Any status: equipment under the pin, or plant-only when there is no equipment. */
export function caseTouchesScope(
  item: { plant: string | null; equipment: { id: string }[] },
  scope: WorkScope,
): boolean {
  if (item.equipment.some((e) => scope.ids.has(e.id))) return true;
  return item.equipment.length === 0 && !!item.plant && scope.plants.has(item.plant);
}

export function orderInScope(
  item: { status: string; plant: string | null; targets: { id: string }[] },
  scope: WorkScope,
): boolean {
  if (!OPEN_ORDER.has(item.status)) return false;
  return orderTouchesScope(item, scope);
}

/** Any status: targets under the pin, or plant-only when there are no targets. */
export function orderTouchesScope(
  item: { plant: string | null; targets: { id: string }[] },
  scope: WorkScope,
): boolean {
  if (item.targets.some((t) => scope.ids.has(t.id))) return true;
  return item.targets.length === 0 && !!item.plant && scope.plants.has(item.plant);
}

/** Alert under the pin via equipment, tags, or plant-only when neither is set. */
export function alertTouchesScope(
  item: {
    plant: string | null;
    equipment: { id: string } | null;
    tags: { id: string }[];
  },
  scope: WorkScope,
): boolean {
  if (item.equipment && scope.ids.has(item.equipment.id)) return true;
  if (item.tags.some((t) => scope.ids.has(t.id))) return true;
  if (!item.equipment && item.tags.length === 0 && item.plant && scope.plants.has(item.plant)) return true;
  return false;
}

/** Proposal under the pin via payload asset ids, else plant code. */
export function proposalTouchesScope(
  item: {
    plant: string | null;
    payload?: Record<string, unknown> | null;
  },
  scope: WorkScope,
): boolean {
  const payload = item.payload ?? {};
  const ids = [payload.equipment_id, payload.tag_id, payload.component_id].filter(
    (x): x is string => typeof x === "string" && x.length > 0,
  );
  if (ids.some((id) => scope.ids.has(id))) return true;
  if (ids.length === 0 && item.plant && scope.plants.has(item.plant)) return true;
  return false;
}

/** Document under the pin via describes ids, or plant-only when describes is empty. */
export function documentTouchesScope(
  item: { plant: string | null; describes: { id: string }[] },
  scope: WorkScope,
): boolean {
  if (item.describes.some((n) => scope.ids.has(n.id))) return true;
  return item.describes.length === 0 && !!item.plant && scope.plants.has(item.plant);
}

/** Search hit under the pin via chunk node_ids. */
export function docHitTouchesScope(item: { node_ids: string[] }, scope: WorkScope): boolean {
  return item.node_ids.some((id) => scope.ids.has(id));
}

export function workBadges<C extends { status: string; plant: string | null; equipment: { id: string }[] }, W extends { status: string; plant: string | null; targets: { id: string }[] }>(
  roots: HierNode[],
  cases: C[],
  orders: W[],
): Map<string, { cases: number; orders: number }> {
  const out = new Map<string, { cases: number; orders: number }>();
  const visit = (n: HierNode) => {
    const scope = workScope(n);
    const c = cases.filter((item) => caseInScope(item, scope)).length;
    const o = orders.filter((item) => orderInScope(item, scope)).length;
    if (c || o) out.set(n.id, { cases: c, orders: o });
    n.children.forEach(visit);
  };
  roots.forEach(visit);
  return out;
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
