"use client";

import { useEffect, useMemo, useState, type ReactNode } from "react";
import { HierIcon } from "@/components/HierIcon";
import { filterTree, type HierNode, type Level } from "@/lib/hierarchy";

const LEVEL: Record<Level, string> = {
  site: "Site",
  plant: "Plant",
  unit: "Unit",
  equipment: "Equip",
  component: "Comp",
  tag: "Tag",
};

export function AssetTree({
  roots,
  selectedId,
  pinnedId,
  onSelect,
  counts,
  headerAction,
}: {
  roots: HierNode[];
  selectedId: string | null;
  pinnedId?: string | null;
  onSelect: (id: string) => void;
  counts?: Map<string, { cases: number; orders: number }>;
  headerAction?: ReactNode;
}) {
  const [q, setQ] = useState("");
  const [open, setOpen] = useState<Set<string>>(() => {
    const ids = new Set<string>();
    for (const r of roots) {
      ids.add(r.id);
      r.children.forEach((c) => ids.add(c.id));
    }
    return ids;
  });
  const shown = useMemo(() => filterTree(roots, q), [roots, q]);

  useEffect(() => {
    if (!selectedId) return;
    const ancestors: string[] = [];
    const walk = (nodes: HierNode[], acc: string[]): boolean => {
      for (const n of nodes) {
        const next = [...acc, n.id];
        if (n.id === selectedId) {
          ancestors.push(...acc);
          return true;
        }
        if (walk(n.children, next)) return true;
      }
      return false;
    };
    walk(roots, []);
    if (!ancestors.length) return;
    setOpen((prev) => {
      const next = new Set(prev);
      ancestors.forEach((id) => next.add(id));
      return next;
    });
  }, [selectedId, roots]);

  const toggle = (id: string) => {
    setOpen((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  return (
    <div className="hier">
      <div className="hier-head">
        <div className="hier-title-row">
          <span className="hier-title">Hierarchy</span>
          {headerAction}
        </div>
        <input
          className="hier-find"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Find element"
          aria-label="Find in the hierarchy"
        />
      </div>
      <div className="hier-tree" role="tree" aria-label="Asset hierarchy">
        {shown.length === 0 && <div className="muted small pad">No matching elements.</div>}
        {shown.map((n) => (
          <Row
            key={n.id}
            node={n}
            depth={0}
            open={open}
            force={q.trim().length > 0}
            selectedId={selectedId}
            pinnedId={pinnedId ?? null}
            counts={counts}
            onToggle={toggle}
            onSelect={onSelect}
          />
        ))}
      </div>
    </div>
  );
}

function Row({
  node,
  depth,
  open,
  force,
  selectedId,
  pinnedId,
  counts,
  onToggle,
  onSelect,
}: {
  node: HierNode;
  depth: number;
  open: Set<string>;
  force: boolean;
  selectedId: string | null;
  pinnedId: string | null;
  counts?: Map<string, { cases: number; orders: number }>;
  onToggle: (id: string) => void;
  onSelect: (id: string) => void;
}) {
  const hasKids = node.children.length > 0;
  const expanded = force || open.has(node.id);
  // Keep label and secondary code separate — never concatenate into one string.
  const code = node.code && node.code !== node.label ? node.code : null;
  const count = counts?.get(node.id);
  const selected = node.id === selectedId;
  const scoped = node.id === pinnedId;
  const status = node.status ?? "ok";
  const tip = [
    node.label,
    code,
    scoped ? "Scoped filter" : null,
    count?.cases ? `${count.cases} open cases` : null,
    count?.orders ? `${count.orders} open work orders` : null,
  ]
    .filter(Boolean)
    .join(" · ");

  return (
    <div role="treeitem" aria-expanded={hasKids ? expanded : undefined} aria-selected={selected}>
      <div
        className={`hier-row${selected ? " on" : ""}${scoped && !selected ? " pinned" : ""}`}
        style={{ ["--hier-depth" as string]: String(depth) }}
      >
        {hasKids ? (
          <button type="button" className="hier-twist" aria-label={expanded ? "Collapse" : "Expand"} onClick={() => onToggle(node.id)}>
            {expanded ? "▾" : "▸"}
          </button>
        ) : (
          <span className="hier-twist spacer" aria-hidden />
        )}
        <button type="button" className="hier-pick" title={tip} onClick={() => onSelect(node.id)}>
          <span className="hier-name">
            <HierIcon level={node.level} />
            <span className={`hier-dot status-${status}`} title={status === "ok" ? "ok" : status.replaceAll("_", " ")} />
            <span className="hier-label">{node.label}</span>
          </span>
          <span className="hier-meta">
            <span className="hier-level">{LEVEL[node.level]}</span>
            {code ? <span className="hier-code">{code}</span> : null}
            {count?.cases ? (
              <span className="hier-count">
                {count.cases} {count.cases === 1 ? "case" : "cases"}
              </span>
            ) : null}
            {count?.orders ? (
              <span className="hier-count">
                {count.orders} {count.orders === 1 ? "work order" : "work orders"}
              </span>
            ) : null}
          </span>
        </button>
      </div>
      {hasKids &&
        expanded &&
        node.children.map((c) => (
          <Row
            key={c.id}
            node={c}
            depth={depth + 1}
            open={open}
            force={force}
            selectedId={selectedId}
            pinnedId={pinnedId}
            counts={counts}
            onToggle={onToggle}
            onSelect={onSelect}
          />
        ))}
    </div>
  );
}
