"use client";

import { useEffect, useMemo, useState } from "react";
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
  onSelect,
}: {
  roots: HierNode[];
  selectedId: string | null;
  onSelect: (id: string) => void;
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
        <span className="hier-title">Hierarchy</span>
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
          <Row key={n.id} node={n} depth={0} open={open} force={q.trim().length > 0} selectedId={selectedId} onToggle={toggle} onSelect={onSelect} />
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
  onToggle,
  onSelect,
}: {
  node: HierNode;
  depth: number;
  open: Set<string>;
  force: boolean;
  selectedId: string | null;
  onToggle: (id: string) => void;
  onSelect: (id: string) => void;
}) {
  const hasKids = node.children.length > 0;
  const expanded = force || open.has(node.id);
  return (
    <div role="treeitem" aria-expanded={hasKids ? expanded : undefined} aria-selected={node.id === selectedId}>
      <div className={`hier-row${node.id === selectedId ? " on" : ""}`} style={{ paddingLeft: 8 + depth * 14 }}>
        {hasKids ? (
          <button type="button" className="hier-twist" aria-label={expanded ? "Collapse" : "Expand"} onClick={() => onToggle(node.id)}>
            {expanded ? "▾" : "▸"}
          </button>
        ) : (
          <span className="hier-twist spacer" />
        )}
        <button type="button" className="hier-pick" onClick={() => onSelect(node.id)}>
          {node.status && <span className={`hier-dot status-${node.status}`} title={node.status.replace("_", " ")} />}
          <span className="hier-level">{LEVEL[node.level]}</span>
          <span className="hier-label">{node.label}</span>
          {node.code && node.code !== node.label && <span className="hier-code">{node.code}</span>}
        </button>
      </div>
      {hasKids && expanded &&
        node.children.map((c) => (
          <Row key={c.id} node={c} depth={depth + 1} open={open} force={force} selectedId={selectedId} onToggle={onToggle} onSelect={onSelect} />
        ))}
    </div>
  );
}
