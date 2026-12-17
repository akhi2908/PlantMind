"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useMemo } from "react";
import { AssetTree } from "@/components/AssetTree";
import { EquipmentPanel } from "@/components/EquipmentPanel";
import { TrendChart } from "@/components/TrendChart";
import { Loading } from "@/components/ui";
import { enc, fmtNum, fmtTime } from "@/lib/format";
import { kpiOff } from "@/lib/attention";
import { buildHierarchy, findNode, pathOf } from "@/lib/hierarchy";
import { useApi } from "@/lib/session";
import type { Kpi, PlantView } from "@/lib/types";

function PlantExplore() {
  const router = useRouter();
  const params = useSearchParams();
  const asset = params.get("asset");
  const plant = useApi<PlantView>("/plant");
  const kpis = useApi<{ kpis: Kpi[] }>("/kpis?hours=72");
  const roots = useMemo(() => (plant.data ? buildHierarchy(plant.data) : []), [plant.data]);
  const selected = findNode(roots, asset) ?? roots[0] ?? null;
  const crumb = pathOf(roots, selected?.id ?? null);
  if (!plant.data) return <Loading error={plant.error} />;
  const select = (id: string) => {
    const next = new URLSearchParams(params.toString());
    next.set("asset", id);
    router.replace(`/plant?${next}`);
  };
  return (
    <div className="plant-explore">
      <aside className="home-tree">
        <AssetTree roots={roots} selectedId={selected?.id ?? null} onSelect={select} />
      </aside>
      <section className="plant-detail">
        {selected && (
          <>
            <header className="detail-head">
              <div>
                <div className="crumb">
                  {crumb.map((n, i) => (
                    <span key={n.id}>
                      {i > 0 && <span className="explore-sep"> / </span>}
                      <button type="button" className="link" onClick={() => select(n.id)}>{n.label}</button>
                    </span>
                  ))}
                </div>
                <h1>{selected.label}</h1>
                <div className="muted small">{levelName(selected.level)}{selected.code ? ` · ${selected.code}` : ""}</div>
              </div>
              <div className="row">
                <Link className="btn" href={`/?asset=${enc(selected.id)}`}>Focus canvas</Link>
                <Link href={`/graph?node=${enc(selected.id)}`}>Graph</Link>
              </div>
            </header>
            <Detail nodeId={selected.id} roots={roots} kpis={kpis.data?.kpis ?? []} onSelect={select} />
          </>
        )}
      </section>
    </div>
  );
}

function levelName(level: string): string {
  if (level === "equipment") return "Equipment";
  if (level === "component") return "Component";
  return level.charAt(0).toUpperCase() + level.slice(1);
}

function Detail({
  nodeId,
  roots,
  kpis,
  onSelect,
}: {
  nodeId: string;
  roots: ReturnType<typeof buildHierarchy>;
  kpis: Kpi[];
  onSelect: (id: string) => void;
}) {
  const node = findNode(roots, nodeId);
  if (!node) return null;
  if (node.level === "equipment" && node.equipment) {
    return <EquipmentPanel key={node.id} eq={node.equipment} onClose={() => node.parentId && onSelect(node.parentId)} />;
  }
  if (node.level === "tag" && node.tag) {
    const parent = node.equipmentId ? findNode(roots, node.equipmentId) : null;
    return (
      <div>
        <AttributeTable rows={tagRows(node.tag)} />
        {parent?.equipment && (
          <EquipmentPanel key={`${parent.id}:${node.tag.id}`} eq={parent.equipment} initialTag={node.tag.id} onClose={() => onSelect(parent.id)} />
        )}
      </div>
    );
  }
  if (node.level === "component") {
    const tags = node.children.filter((c) => c.tag).map((c) => c.tag!);
    return (
      <div>
        <p className="muted small">{tags.length === 0 ? "No attributes on this element." : "Attributes on this element."}</p>
        {tags.length > 0 && <TagTable tags={tags} onSelect={onSelect} />}
        {node.equipmentId && (
          <p className="small"><button type="button" className="link" onClick={() => onSelect(node.equipmentId!)}>Open parent equipment</button></p>
        )}
      </div>
    );
  }
  if (node.level === "plant") {
    const mine = kpis.filter((k) => k.plant === node.code);
    return (
      <div>
        {mine.length > 0 && (
          <section className="kpis">
            {mine.map((k) => (
              <div key={k.id} className={`kpi card${kpiOff(k) ? " off" : ""}`} title={k.description ?? ""}>
                <div className="kpi-name">{k.name}</div>
                <div className="kpi-value">{fmtNum(k.value)} <span className="muted small">{k.units}</span></div>
                <div className="muted small">{k.target != null ? `target ${fmtNum(k.target)}` : ""}</div>
                <TrendChart points={k.series} height={40} target={k.target} bare />
              </div>
            ))}
          </section>
        )}
        <ChildList node={node} onSelect={onSelect} />
      </div>
    );
  }
  return <ChildList node={node} onSelect={onSelect} />;
}

function ChildList({ node, onSelect }: { node: NonNullable<ReturnType<typeof findNode>>; onSelect: (id: string) => void }) {
  if (node.children.length === 0) return <p className="muted">No child elements.</p>;
  return (
    <div className="hier-children">
      {node.children.map((c) => (
        <button key={c.id} type="button" className={`eq${c.status ? ` status-${c.status}` : ""}`} onClick={() => onSelect(c.id)}>
          <span className="hier-level">{c.level}</span>
          <span className="eq-label">{c.label}</span>
          {c.code && <span className="eq-id">{c.code}</span>}
        </button>
      ))}
    </div>
  );
}

function tagRows(tag: NonNullable<ReturnType<typeof findNode>>["tag"]): { name: string; value: string }[] {
  if (!tag) return [];
  return [
    { name: "Value", value: `${fmtNum(tag.value ?? null, 4)} ${tag.units}`.trim() },
    { name: "Role", value: tag.role },
    { name: "Quality", value: tag.quality ? "bad" : tag.value == null ? "no data" : "good" },
    { name: "Time", value: fmtTime(tag.time) },
    { name: "Range", value: tag.range_lo != null || tag.range_hi != null ? `${fmtNum(tag.range_lo)} – ${fmtNum(tag.range_hi)}` : "–" },
  ];
}

function AttributeTable({ rows }: { rows: { name: string; value: string }[] }) {
  return (
    <table className="props">
      <tbody>
        {rows.map((r) => (
          <tr key={r.name}><td className="muted">{r.name}</td><td>{r.value}</td></tr>
        ))}
      </tbody>
    </table>
  );
}

function TagTable({ tags, onSelect }: { tags: NonNullable<ReturnType<typeof findNode>>["tag"][]; onSelect: (id: string) => void }) {
  return (
    <table className="tags">
      <tbody>
        {tags.map((t) => t && (
          <tr key={t.id} onClick={() => onSelect(t.id)}>
            <td className="mono">{t.tag}</td>
            <td>{t.description}</td>
            <td className={`num${t.quality ? " bad" : ""}`}>{fmtNum(t.value ?? null, 4)}</td>
            <td className="muted">{t.units}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default function PlantPage() {
  return (
    <Suspense fallback={<Loading />}>
      <PlantExplore />
    </Suspense>
  );
}
