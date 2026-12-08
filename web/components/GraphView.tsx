"use client";
// Neighbourhood of one node (Cytoscape). Click a node to recentre on it.
import cytoscape, { type Core } from "cytoscape";
import { useEffect, useRef } from "react";

export type GNode = { id: string; type: string; label: string; plant: string | null };
export type GEdge = { src: string; dst: string; type: string };

const COLORS: Record<string, string> = {
  site: "#475569", plant: "#334155", unit: "#64748b", equipment: "#2563eb", component: "#60a5fa", tag: "#94a3b8",
  failure_mode: "#d97706", document: "#7c3aed", alert: "#dc2626", case: "#e11d48", work_order: "#059669",
  proposal: "#0d9488", spare_part: "#a16207", role: "#78716c",
};

export function GraphView({ center, nodes, edges, onSelect }: { center: string; nodes: GNode[]; edges: GEdge[]; onSelect: (id: string) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const cy = useRef<Core | null>(null);
  useEffect(() => {
    if (!box.current) return;
    const short = (n: GNode) => (n.label.length > 28 ? n.label.slice(0, 26) + "…" : n.label);
    cy.current?.destroy();
    cy.current = cytoscape({
      container: box.current,
      elements: [
        ...nodes.map((n) => ({ data: { id: n.id, label: short(n), type: n.type, center: n.id === center ? 1 : 0 } })),
        ...edges.map((e, i) => ({ data: { id: `e${i}`, source: e.src, target: e.dst, label: e.type } })),
      ],
      style: [
        { selector: "node", style: { "background-color": (el: cytoscape.NodeSingular) => COLORS[el.data("type")] ?? "#999",
            label: "data(label)", "font-size": 10, color: "#1e293b", "text-valign": "bottom", "text-margin-y": 4, width: 18, height: 18 } },
        { selector: "node[center = 1]", style: { width: 30, height: 30, "border-width": 3, "border-color": "#0f172a", "font-weight": "bold" } },
        { selector: "edge", style: { width: 1.2, "line-color": "#cbd5e1", "target-arrow-color": "#cbd5e1", "target-arrow-shape": "triangle",
            "curve-style": "bezier", label: "data(label)", "font-size": 8, color: "#94a3b8", "text-rotation": "autorotate" } },
      ],
      // rings around the centre node: one ring per hop
      layout: { name: "breadthfirst", roots: [center], circle: true, spacingFactor: 1.4, animate: false, padding: 40 },
      wheelSensitivity: 0.3,
      minZoom: 0.2,
      maxZoom: 1.6,
    });
    cy.current.on("tap", "node", (e) => onSelect(e.target.id()));
    return () => cy.current?.destroy();
  }, [center, nodes, edges, onSelect]);
  return <div ref={box} className="graph" />;
}

export const NODE_COLORS = COLORS;
