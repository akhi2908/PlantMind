"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { AssetTree } from "@/components/AssetTree";
import {
  STAGE_H,
  STAGE_W,
  applyFocus,
  buildAttention,
  graphNode,
  heatBlobs,
  kpiOff,
  layoutSchematic,
  placeCards,
  shapeBounds,
  type Flow,
  type Role,
} from "@/lib/attention";
import { fmtNum } from "@/lib/format";
import { buildHierarchy, findNode, focusEquipment, workBadges } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { useSession } from "@/lib/session";
import type { CaseSummary, Kpi, PlantView, Proposal, WorkOrder } from "@/lib/types";

const LAYERS = [
  ["process", "Process"],
  ["heatmap", "Heatmap"],
  ["graph", "Graph"],
  ["attention", "Attention"],
] as const;

type LayerKey = (typeof LAYERS)[number][0];

export function AttentionHome({
  role,
  view,
  kpis,
  cases,
  workOrders,
  proposals,
  loaded,
  errored,
  assetId,
  onSelectAsset,
  onClearAsset,
}: {
  role: Role;
  view: PlantView;
  kpis: Kpi[];
  cases: CaseSummary[];
  workOrders: WorkOrder[];
  proposals: Proposal[];
  loaded: boolean;
  errored: boolean;
  assetId: string | null;
  onSelectAsset: (id: string) => void;
  onClearAsset: () => void;
}) {
  const { pin, setPin } = useHierarchyPin();
  const roots = useMemo(() => buildHierarchy(view), [view]);
  const counts = useMemo(() => workBadges(roots, cases, workOrders), [roots, cases, workOrders]);
  const selected = findNode(roots, assetId);
  const pinned = findNode(roots, pin?.id);
  // Soft-focus: page ?asset= wins; otherwise stored global scope focuses the canvas.
  const focusSource = selected ?? pinned;
  const focusIds = focusEquipment(focusSource);
  const pickAsset = (id: string) => {
    const node = findNode(roots, id);
    if (node) setPin({ id: node.id, label: node.label });
    onSelectAsset(id);
  };
  const model = useMemo(
    () => buildAttention({ role, plants: view.plants, kpis, cases, workOrders, proposals }),
    [role, view.plants, kpis, cases, workOrders, proposals],
  );
  const viewed = useMemo(() => applyFocus(model, focusIds), [model, focusIds]);
  const hot = useMemo(() => {
    const ids = new Set<string>();
    for (const p of view.plants)
      for (const u of p.units)
        for (const e of u.equipment)
          if (e.status !== "ok") ids.add(e.id);
    for (const item of model.items) if (item.equipmentId) ids.add(item.equipmentId);
    return ids;
  }, [view.plants, model.items]);
  const fetchIds = useMemo(() => {
    const ids = [
      ...view.plants.map((p) => p.id),
      ...view.plants.flatMap((p) => p.units.map((u) => u.id)),
      ...[...hot].slice(0, 12),
    ];
    return Array.from(new Set(ids));
  }, [view.plants, hot]);
  const flows = useFlows(fetchIds);
  const schematic = useMemo(() => layoutSchematic(view.plants, flows, hot), [view.plants, flows, hot]);
  const cards = useMemo(
    () => placeCards(viewed.items, schematic.boxes, schematic.width, schematic.height),
    [viewed.items, schematic],
  );
  const blobs = useMemo(
    () => heatBlobs(viewed.heat, schematic.boxes, !focusIds && model.quiet),
    [viewed.heat, schematic.boxes, focusIds, model.quiet],
  );
  const [layers, setLayers] = useState<Record<LayerKey, boolean>>({
    process: true,
    heatmap: true,
    graph: true,
    attention: true,
  });
  const [treeOpen, setTreeOpen] = useState(true);
  const quiet = loaded && !errored && !focusIds && model.quiet;
  const off = model.kpis.filter(kpiOff);

  return (
    <div className={`home-grid${treeOpen ? "" : " tree-shut"}`}>
      {treeOpen && (
        <aside className="home-tree">
          <AssetTree roots={roots} selectedId={assetId ?? pin?.id ?? null} pinnedId={pin?.id ?? null} onSelect={pickAsset} counts={counts} />
        </aside>
      )}
      <div className="home-main">
        <Pulse off={off} counts={model.counts} />
        {errored && <div className="error small">Some plant records could not be loaded. The map is using what arrived.</div>}
        <div className="canvas-hud">
          <div>
            <h1 className="canvas-title">Attention</h1>
            <p className="canvas-lede">What needs you now, on the plant</p>
          </div>
          <div className="hud-actions">
            <button type="button" className="tiny" onClick={() => setTreeOpen((v) => !v)}>
              {treeOpen ? "Hide hierarchy" : "Hierarchy"}
            </button>
            {selected && (
              <span className="focus-chip">
                {selected.label}
                <Link href={`/plant?asset=${encodeURIComponent(selected.id)}`}>Details</Link>
                <Link href={`/graph?node=${encodeURIComponent(selected.id)}`}>Graph</Link>
                <button type="button" className="link" onClick={onClearAsset}>Clear</button>
              </span>
            )}
            {!selected && pinned && (
              <span className="focus-chip">
                Soft focus · {pinned.label}
                <Link href={`/plant?asset=${encodeURIComponent(pinned.id)}`}>Details</Link>
                <Link href={`/graph?node=${encodeURIComponent(pinned.id)}`}>Graph</Link>
              </span>
            )}
            {quiet && <span className="all-clear-status">All clear</span>}
          </div>
        </div>
        <div className="layer-legend" role="group" aria-label="Canvas layers">
          <span className="hint">Layers</span>
          {LAYERS.map(([key, label]) => (
            <label key={key} className="layer-tog" data-off={layers[key] ? "false" : "true"}>
              <input
                type="checkbox"
                checked={layers[key]}
                onChange={() => setLayers((s) => ({ ...s, [key]: !s[key] }))}
              />
              {label}
            </label>
          ))}
          <span className="hint">criticality heat, cards stay on top</span>
        </div>
        <div className="canvas-board">
          <div className="canvas-map" style={{ aspectRatio: `${STAGE_W} / ${STAGE_H}` }}>
            <ProcessLayer hidden={!layers.process} schematic={schematic} focusIds={focusIds} primaryId={primaryOf(focusSource)} />
            <HeatLayer hidden={!layers.heatmap} blobs={blobs} />
            <GraphLayer hidden={!layers.graph} names={!layers.process} schematic={schematic} focusIds={focusIds} primaryId={primaryOf(focusSource)} />
          </div>
          <div className={`layer layer-attn${layers.attention ? "" : " is-hidden"}`}>
            {quiet && cards.length === 0 && <div className="all-clear-banner">All clear</div>}
            {focusIds && cards.length === 0 && <div className="all-clear-banner">Nothing on this element</div>}
            {cards.map((card) => (
              <span key={`pin-${card.id}`} className={`pin ${card.pin}`} style={{ top: `${card.pinY}%`, left: `${card.pinX}%` }} />
            ))}
            {cards.map((card) => (
              <a
                key={card.id}
                className={`attn ${card.weight} ${card.kind}`}
                href={card.href}
                style={{ top: `${card.top}%`, left: `${card.left}%`, animationDelay: `${40 * (card.order + 1)}ms` }}
              >
                <span className="attn-meta">
                  <span className={`badge attn-${card.kind}`}>{labelOf(card.kind)}</span>
                  {card.plant && <span className="plant-code">{card.plant}</span>}
                  {card.severity && <span className={`sev sev-${card.severity}`}>{card.severity}</span>}
                </span>
                <span className="attn-title">{card.title}</span>
                <span className="attn-why">{card.why}</span>
                <span className="attn-row">
                  <span />
                  <span className={card.weight === "soft" ? "btn btn-ghost" : "btn"}>{card.cta}</span>
                </span>
              </a>
            ))}
          </div>
        </div>
        <p className="canvas-footnote">Simplified layout from the plant hierarchy and recorded feeds. Not a certified drawing.</p>
      </div>
    </div>
  );
}

function primaryOf(node: ReturnType<typeof findNode>): string | null {
  if (!node) return null;
  if (node.level === "equipment") return node.id;
  return node.equipmentId;
}

function labelOf(kind: string): string {
  if (kind === "work_order") return "Work order";
  if (kind === "control_loop") return "Control loop";
  if (kind === "kpi") return "KPI";
  return kind.charAt(0).toUpperCase() + kind.slice(1);
}

function Pulse({
  off,
  counts,
}: {
  off: Kpi[];
  counts: { offTarget: number; openCases: number; pending: number };
}) {
  const cases = counts.openCases === 1 ? "1 open case" : `${counts.openCases} open cases`;
  return (
    <div className="pulse-strip" aria-label="Plant pulse">
      <span className="pulse-label">Plant pulse</span>
      <span className="pulse-summary">
        {counts.offTarget} off target · {cases} · {counts.pending} pending
      </span>
      <div className="pulse-kpis">
        {off.slice(0, 4).map((k) => (
          <div key={k.id} className="pulse-kpi off" title={k.description ?? k.name}>
            <span className="kpi-label">{k.name}</span>
            <span className="kpi-val">{fmtNum(k.value)} {k.units}</span>
          </div>
        ))}
        <div className="pulse-kpi">
          <span className="kpi-label">Cases</span>
          <span className="kpi-val">{counts.openCases}</span>
        </div>
        <div className="pulse-kpi">
          <span className="kpi-label">Pending</span>
          <span className="kpi-val">{counts.pending}</span>
        </div>
      </div>
    </div>
  );
}

function useFlows(ids: string[]): Flow[] {
  const { api, sid, version } = useSession();
  const key = ids.join("|");
  const [flows, setFlows] = useState<Flow[]>([]);
  useEffect(() => {
    if (!sid || !key) return;
    let cancel = false;
    const list = key.split("|");
    (async () => {
      const out: Flow[] = [];
      for (let i = 0; i < list.length; i += 8) {
        const part = list.slice(i, i + 8);
        const graphs = await Promise.all(
          part.map((id) =>
            api<{ edges: { src: string; dst: string; type: string }[] }>(
              `/graph?node_id=${encodeURIComponent(id)}&depth=1`,
            ).catch(() => null),
          ),
        );
        for (const g of graphs) {
          for (const e of g?.edges ?? []) if (e.type === "feeds") out.push({ src: e.src, dst: e.dst });
        }
      }
      if (cancel) return;
      const seen = new Set<string>();
      setFlows(out.filter((f) => {
        const k = `${f.src}>${f.dst}`;
        if (seen.has(k)) return false;
        seen.add(k);
        return true;
      }));
    })();
    return () => {
      cancel = true;
    };
  }, [sid, key, version, api]);
  return flows;
}

type Schematic = ReturnType<typeof layoutSchematic>;

function boxClass(status: string, dim: boolean, primary: boolean): string {
  return `map-box status-${status}${dim ? " dim" : ""}${primary ? " is-focus" : ""}`;
}

/** DCS / P&ID silhouettes — each class must read differently at ~100px. */
function EquipShape({ b, cls }: { b: Schematic["boxes"][number]; cls: string }) {
  const o = shapeBounds(b);
  const cx = o.x + o.w / 2;
  const cy = o.y + o.h / 2;
  const fillH = "url(#eqFillH)";
  const fillV = "url(#eqFillV)";

  if (b.shape === "valve") {
    // Control valve: bowtie body + actuator stem + handwheel.
    const inset = Math.max(1.5, Math.min(o.w, o.h) * 0.1);
    const half = Math.max(3.5, Math.min(o.w, o.h) * 0.36);
    const stemTop = o.y + Math.max(1, o.h * 0.08);
    const wheelR = Math.max(2.2, Math.min(o.w, o.h) * 0.16);
    return (
      <g className="eq-body">
        <path
          className={cls}
          fill={fillH}
          d={`M ${o.x + inset} ${cy - half} L ${cx} ${cy} L ${o.x + inset} ${cy + half} Z M ${o.x + o.w - inset} ${cy - half} L ${cx} ${cy} L ${o.x + o.w - inset} ${cy + half} Z`}
        />
        <path d={`M ${cx} ${cy} V ${stemTop + wheelR}`} className="eq-detail" />
        <circle cx={cx} cy={stemTop + wheelR} r={wheelR} className={cls} fill={fillV} />
        <path
          d={`M ${cx - wheelR * 0.7} ${stemTop + wheelR} H ${cx + wheelR * 0.7} M ${cx} ${stemTop + wheelR - wheelR * 0.7} V ${stemTop + wheelR + wheelR * 0.7}`}
          className="eq-detail"
        />
      </g>
    );
  }

  if (b.shape === "exchanger") {
    // Shell-and-tube: flat tube-sheet ends (not a stadium), tube bank, shell nozzles.
    const cap = Math.max(4, Math.min(8, o.h * 0.35));
    const bodyX = o.x + cap;
    const bodyW = Math.max(12, o.w - cap * 2);
    const tubes = [0.28, 0.5, 0.72]
      .map((t) => `M ${bodyX + 3} ${o.y + o.h * t} H ${bodyX + bodyW - 3}`)
      .join(" ");
    return (
      <g className="eq-body">
        <rect x={bodyX} y={o.y} width={bodyW} height={o.h} rx={2} className={cls} fill={fillH} />
        <rect x={o.x} y={o.y} width={cap} height={o.h} rx={1} className={cls} fill={fillV} />
        <rect x={o.x + o.w - cap} y={o.y} width={cap} height={o.h} rx={1} className={cls} fill={fillV} />
        <path d={tubes} className="eq-line" />
        <path
          d={`M ${cx - 4} ${o.y} V ${o.y - 3} M ${cx + 4} ${o.y} V ${o.y - 3} M ${cx - 4} ${o.y + o.h} V ${o.y + o.h + 3} M ${cx + 4} ${o.y + o.h} V ${o.y + o.h + 3}`}
          className="eq-detail"
        />
      </g>
    );
  }

  if (b.shape === "pump") {
    // Centrifugal pump: volute circle, discharge triangle, baseplate.
    const r = Math.min(o.w, o.h - 6) / 2;
    const ccx = o.x + r;
    const ccy = o.y + r;
    const tip = o.x + o.w;
    const half = r * 0.55;
    const baseY = o.y + o.h - 3;
    return (
      <g className="eq-body">
        <path d={`M ${o.x + 2} ${baseY} H ${Math.min(tip - 2, ccx + r + 10)}`} className="eq-detail" />
        <circle cx={ccx} cy={ccy} r={r} className={cls} fill={fillV} />
        <path d={`M ${ccx + r * 0.15} ${ccy - half} L ${tip} ${ccy} L ${ccx + r * 0.15} ${ccy + half} Z`} className={cls} fill={fillH} />
        <circle cx={ccx} cy={ccy} r={Math.max(2.2, r * 0.32)} className="eq-detail" fill="none" />
        <path d={`M ${ccx} ${ccy - r * 0.32} V ${ccy + r * 0.32} M ${ccx - r * 0.32} ${ccy} H ${ccx + r * 0.32}`} className="eq-detail" />
      </g>
    );
  }

  if (b.shape === "compressor") {
    // Multi-ring centrifugal: concentric rings + wide discharge wedge.
    const r = o.h / 2;
    const ccx = o.x + r;
    const ccy = o.y + r;
    const tip = o.x + o.w;
    const half = r * 0.78;
    return (
      <g className="eq-body">
        <circle cx={ccx} cy={ccy} r={r} className={cls} fill={fillV} />
        <circle cx={ccx} cy={ccy} r={r * 0.62} className="eq-detail" fill="none" />
        <circle cx={ccx} cy={ccy} r={r * 0.32} className="eq-detail" fill="none" />
        <path d={`M ${ccx + r * 0.1} ${ccy - half} L ${tip} ${ccy} L ${ccx + r * 0.1} ${ccy + half} Z`} className={cls} fill={fillH} />
        <path d={`M ${ccx - r * 0.15} ${ccy} H ${ccx + r * 0.55}`} className="eq-line" />
      </g>
    );
  }

  if (b.shape === "reactor") {
    // Jacketed vessel + mixer stem (distinct from plain process vessel).
    const inset = 3;
    const dish = Math.min((o.w - inset * 2) * 0.42, 8);
    const ix = o.x + inset;
    const iw = o.w - inset * 2;
    const icx = ix + iw / 2;
    const outer = [
      `M ${o.x} ${o.y + dish + 2}`,
      `Q ${o.x} ${o.y} ${cx} ${o.y}`,
      `Q ${o.x + o.w} ${o.y} ${o.x + o.w} ${o.y + dish + 2}`,
      `L ${o.x + o.w} ${o.y + o.h - dish - 2}`,
      `Q ${o.x + o.w} ${o.y + o.h} ${cx} ${o.y + o.h}`,
      `Q ${o.x} ${o.y + o.h} ${o.x} ${o.y + o.h - dish - 2}`,
      "Z",
    ].join(" ");
    const inner = [
      `M ${ix} ${o.y + dish + 3}`,
      `Q ${ix} ${o.y + 3} ${icx} ${o.y + 3}`,
      `Q ${ix + iw} ${o.y + 3} ${ix + iw} ${o.y + dish + 3}`,
      `L ${ix + iw} ${o.y + o.h - dish - 3}`,
      `Q ${ix + iw} ${o.y + o.h - 3} ${icx} ${o.y + o.h - 3}`,
      `Q ${ix} ${o.y + o.h - 3} ${ix} ${o.y + o.h - dish - 3}`,
      "Z",
    ].join(" ");
    const stemTop = o.y + dish + 6;
    const stemBot = o.y + o.h - dish - 8;
    return (
      <g className="eq-body">
        <path d={outer} className={cls} fill={fillV} />
        <path d={inner} className="eq-detail" fill="none" />
        <path d={`M ${icx} ${stemTop} V ${stemBot}`} className="eq-line" />
        <path
          d={`M ${icx - iw * 0.28} ${stemBot - 2} H ${icx + iw * 0.28} M ${icx - iw * 0.2} ${cy} H ${icx + iw * 0.2}`}
          className="eq-line"
        />
      </g>
    );
  }

  if (b.shape === "vessel") {
    // Process vessel: dish heads + side nozzle stubs.
    const dish = Math.min(o.w * 0.45, 9);
    const body = [
      `M ${o.x} ${o.y + dish}`,
      `Q ${o.x} ${o.y} ${cx} ${o.y}`,
      `Q ${o.x + o.w} ${o.y} ${o.x + o.w} ${o.y + dish}`,
      `L ${o.x + o.w} ${o.y + o.h - dish}`,
      `Q ${o.x + o.w} ${o.y + o.h} ${cx} ${o.y + o.h}`,
      `Q ${o.x} ${o.y + o.h} ${o.x} ${o.y + o.h - dish}`,
      "Z",
    ].join(" ");
    return (
      <g className="eq-body">
        <path d={body} className={cls} fill={fillV} />
        <path
          d={`M ${o.x + 2} ${o.y + dish + 1} H ${o.x + o.w - 2} M ${o.x + 2} ${o.y + o.h - dish - 1} H ${o.x + o.w - 2}`}
          className="eq-detail"
        />
        <path
          d={`M ${o.x + o.w} ${cy - 3.5} H ${o.x + o.w + 4} V ${cy + 3.5} H ${o.x + o.w} M ${o.x} ${cy - 2.5} H ${o.x - 3} V ${cy + 2.5} H ${o.x}`}
          className={cls}
          fill={fillH}
        />
      </g>
    );
  }

  if (b.shape === "tank") {
    // Vertical bulk tank: flat roof, cylindrical wall, skirt feet.
    const roof = Math.max(4, o.h * 0.12);
    const skirt = Math.max(3, o.h * 0.1);
    const wallH = Math.max(10, o.h - roof - skirt);
    return (
      <g className="eq-body">
        <path
          d={`M ${o.x + 2} ${o.y + roof} Q ${cx} ${o.y} ${o.x + o.w - 2} ${o.y + roof}`}
          className={cls}
          fill={fillV}
        />
        <rect x={o.x} y={o.y + roof} width={o.w} height={wallH} className={cls} fill={fillH} />
        <path d={`M ${o.x + 3} ${o.y + roof + wallH * 0.45} H ${o.x + o.w - 3}`} className="eq-detail" />
        <path
          d={`M ${o.x + 4} ${o.y + roof + wallH} V ${o.y + o.h} M ${o.x + o.w - 4} ${o.y + roof + wallH} V ${o.y + o.h} M ${o.x + 2} ${o.y + o.h} H ${o.x + o.w - 2}`}
          className="eq-detail"
        />
      </g>
    );
  }

  // Unknown / skid package — readable block with corner brackets.
  const br = 5;
  return (
    <g className="eq-body">
      <rect x={o.x} y={o.y} width={o.w} height={o.h} rx={3} className={cls} fill={fillV} />
      <path
        d={`M ${o.x + br} ${o.y + 2} H ${o.x + 2} V ${o.y + br} M ${o.x + o.w - br} ${o.y + 2} H ${o.x + o.w - 2} V ${o.y + br} M ${o.x + br} ${o.y + o.h - 2} H ${o.x + 2} V ${o.y + o.h - br} M ${o.x + o.w - br} ${o.y + o.h - 2} H ${o.x + o.w - 2} V ${o.y + o.h - br}`}
        className="eq-detail"
      />
      <path d={`M ${o.x + 8} ${o.y + o.h * 0.35} H ${o.x + o.w - 8}`} className="eq-line" />
    </g>
  );
}

function EquipLabels({ b }: { b: Schematic["boxes"][number] }) {
  if (b.valve || b.w < 48) return null;
  return (
    <>
      <text className="map-id" x={b.cx} y={b.y + 11} textAnchor="middle">
        {clip(b.localId, 14)}
      </text>
      <text className="map-name" x={b.cx} y={b.y + b.h - 2} textAnchor="middle">
        {clip(b.label, 18)}
      </text>
    </>
  );
}

function ProcessLayer({
  hidden,
  schematic,
  focusIds,
  primaryId,
}: {
  hidden: boolean;
  schematic: Schematic;
  focusIds: Set<string> | null;
  primaryId: string | null;
}) {
  return (
    <div className={`layer layer-process${hidden ? " is-hidden" : ""}`}>
      <svg viewBox={`0 0 ${schematic.width} ${schematic.height}`} role="img" aria-label="Plant schematic">
        <defs>
          <marker id="flow-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
            <path d="M0,0.6 L7.2,4 L0,7.4 Z" fill="#3e5566" />
          </marker>
          <linearGradient id="eqFillV" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#fbfcfd" />
            <stop offset="55%" stopColor="#eef3f7" />
            <stop offset="100%" stopColor="#d9e3ec" />
          </linearGradient>
          <linearGradient id="eqFillH" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#d8e2eb" />
            <stop offset="22%" stopColor="#f7fafc" />
            <stop offset="78%" stopColor="#eef3f7" />
            <stop offset="100%" stopColor="#d4dee8" />
          </linearGradient>
        </defs>
        {schematic.dividers.map((x) => (
          <line key={x} x1={x} y1={40} x2={x} y2={schematic.height - 28} className="map-divider" />
        ))}
        {schematic.titles.map((t) => (
          <text key={t.text} className="map-title" x={t.x} y={t.y}>{clip(t.text, 42)}</text>
        ))}
        {schematic.unitLabels.map((t) => (
          <text key={`${t.x}-${t.y}-${t.text}`} className="map-unit" x={t.x} y={t.y}>{clip(t.text, 28)}</text>
        ))}
        {schematic.pipes.map((p, i) => (
          <g key={i}>
            <path d={p.d} className="pipe-halo" />
            <path d={p.d} className={p.inferred ? "pipe inferred" : "pipe"} markerEnd="url(#flow-arrow)" />
          </g>
        ))}
        {schematic.boxes.map((b) => {
          const dim = !!focusIds && !focusIds.has(b.id);
          const primary = b.id === primaryId;
          return (
            <a key={b.id} href={`/plant?asset=${encodeURIComponent(b.id)}`}>
              <g className={dim ? "dim" : undefined}>
                <EquipShape b={b} cls={boxClass(b.status, false, primary)} />
              </g>
              <EquipLabels b={b} />
            </a>
          );
        })}
      </svg>
    </div>
  );
}

function HeatLayer({ hidden, blobs }: { hidden: boolean; blobs: ReturnType<typeof heatBlobs> }) {
  return (
    <div className={`layer layer-heatmap${hidden ? " is-hidden" : ""}`}>
      <svg viewBox={`0 0 ${STAGE_W} ${STAGE_H}`} aria-hidden="true">
        <defs>
          <radialGradient id="heat-crit" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#c62828" stopOpacity="0.5" />
            <stop offset="45%" stopColor="#ea580c" stopOpacity="0.22" />
            <stop offset="100%" stopColor="#ea580c" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="heat-high" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#d97706" stopOpacity="0.4" />
            <stop offset="55%" stopColor="#f59e0b" stopOpacity="0.14" />
            <stop offset="100%" stopColor="#f59e0b" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="heat-med" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#b45309" stopOpacity="0.4" />
            <stop offset="60%" stopColor="#f59e0b" stopOpacity="0.16" />
            <stop offset="100%" stopColor="#fbbf24" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="heat-soft" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#0e7490" stopOpacity="0.32" />
            <stop offset="70%" stopColor="#0e7490" stopOpacity="0.08" />
            <stop offset="100%" stopColor="#0e7490" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="heat-low" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#0b6e66" stopOpacity="0.16" />
            <stop offset="100%" stopColor="#0b6e66" stopOpacity="0" />
          </radialGradient>
        </defs>
        {blobs.map((b) => (
          <ellipse key={b.id} className="heat-blob" cx={b.cx} cy={b.cy} rx={b.rx} ry={b.ry} fill={`url(#heat-${b.band})`} />
        ))}
      </svg>
      <div className="heat-key" aria-hidden="true">
        <span>Heat</span>
        <i className="swatch crit" /> crit
        <i className="swatch high" /> high
        <i className="swatch med" /> med
        <i className="swatch soft" /> soft
      </div>
    </div>
  );
}

function GraphLayer({
  hidden,
  names,
  schematic,
  focusIds,
  primaryId,
}: {
  hidden: boolean;
  names: boolean;
  schematic: Schematic;
  focusIds: Set<string> | null;
  primaryId: string | null;
}) {
  return (
    <div className={`layer layer-graph${hidden ? " is-hidden" : ""}`}>
      <svg viewBox={`0 0 ${schematic.width} ${schematic.height}`} aria-hidden="true">
        <defs>
          <marker id="graph-arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
            <path d="M0,0.6 L7.2,4 L0,7.4 Z" fill="#0b6e66" />
          </marker>
        </defs>
        {schematic.links.map((p, i) => {
          const dim = !!focusIds && !focusIds.has(p.src) && !focusIds.has(p.dst);
          const cls = `${p.inferred ? " faint" : ""}${dim ? " dim" : ""}`;
          return (
            <g key={i}>
              <path d={p.d} className={`g-edge-halo${cls}`} />
              <path d={p.d} className={`g-edge${cls}`} markerEnd="url(#graph-arrow)" />
            </g>
          );
        })}
        {graphNodes(schematic).map((b) => {
          const dim = !!focusIds && !focusIds.has(b.id);
          const tone = b.status === "fault" ? "fault" : b.status === "control_loop" || b.status === "upstream" ? "warn" : "";
          const node = graphNode(b);
          return (
            <g key={b.id} className={dim ? "dim" : undefined}>
              <circle cx={node.x} cy={node.y} r={node.r} className={`g-node ${tone}${b.id === primaryId ? " is-focus" : ""}`} />
              {names && <text className="g-node-label" x={node.x} y={node.y + node.r + 11}>{clip(b.localId, 8)}</text>}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

function graphNodes(schematic: Schematic): Schematic["boxes"] {
  const used = new Set(schematic.links.flatMap((l) => [l.src, l.dst]));
  return schematic.boxes.filter((b) => {
    if (!b.valve || used.has(b.id)) return true;
    return !schematic.boxes.some((o) => o.unitId === b.unitId && !o.valve);
  });
}

function clip(s: string, n: number): string {
  const t = s.trim();
  return t.length <= n ? t : `${t.slice(0, n - 1)}…`;
}
