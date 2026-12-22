"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useState } from "react";
import { useApi } from "@/lib/session";
import { enc } from "@/lib/format";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { Brief } from "@/lib/types";
import { GraphView, NODE_COLORS, type GEdge, type GNode } from "@/components/GraphView";
import { ModeNav } from "@/components/ModeNav";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { KNOWLEDGE_LINKS } from "@/lib/modes";
import { Loading } from "@/components/ui";

type G = { center: string; nodes: (GNode & { props: Record<string, unknown>; source: string; confidence: number; time: string | null })[]; edges: GEdge[] };

function Graph() {
  const params = useSearchParams();
  const router = useRouter();
  const { pin } = useHierarchyPin();
  const plants = useApi<Brief[]>("/nodes?type=plant");
  const node = params.get("node") ?? pin?.id ?? plants.data?.[0]?.id ?? null;
  const [depth, setDepth] = useState(1);
  const { data, error } = useApi<G>(node ? `/graph?node_id=${enc(node)}&depth=${depth}` : null, [node, depth]);
  const select = useCallback((id: string) => router.push(`/graph?node=${enc(id)}`), [router]);
  const c = data?.nodes.find((n) => n.id === data.center);
  const href = (id: string) => (id.startsWith("case:") ? `/cases?id=${enc(id)}` : id.startsWith("doc:") ? `/documents/${enc(id)}` : null);
  return (
    <div>
      <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
      <h1>Connections</h1>
      <PinnedFilterBanner />
      <div className="row small">
        Start from:{" "}
        {plants.data?.map((p) => <button key={p.id} className="tiny" onClick={() => select(p.id)}>{p.label}</button>)}
        {pin && (
          <button type="button" className="tiny primary" onClick={() => select(pin.id)}>
            Scoped · {pin.label}
          </button>
        )}
        <span className="sep" /> Depth:
        {[1, 2].map((d) => <button key={d} className={d === depth ? "primary tiny" : "tiny"} onClick={() => setDepth(d)}>{d}</button>)}
      </div>
      {!data ? <Loading error={error === "no such node at this plant time" ? "That record doesn't exist yet at your plant time." : error} /> : (
        <div className="split">
          <GraphView center={data.center} nodes={data.nodes} edges={data.edges} onSelect={select} />
          <div className="side card">
            {c && (
              <>
                <h3>{c.label}</h3>
                <div className="muted small">{c.id} · {c.type} · source {c.source} · confidence {Math.round(c.confidence * 100)}%</div>
                {href(c.id) && <p><Link href={href(c.id)!}>Open →</Link></p>}
                <table className="props small"><tbody>
                  {Object.entries(c.props).filter(([, v]) => v !== null && v !== "" && !(typeof v === "object" && Object.keys(v as object).length === 0)).map(([k, v]) => (
                    <tr key={k}><td className="muted">{k}</td><td>{typeof v === "object" ? JSON.stringify(v) : String(v)}</td></tr>
                  ))}
                </tbody></table>
              </>
            )}
            <h4>Legend</h4>
            <div className="legend small">
              {Array.from(new Set(data.nodes.map((n) => n.type))).map((t) => (
                <span key={t}><span className="dot-legend" style={{ background: NODE_COLORS[t] }} /> {t}</span>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function GraphPage() {
  return <Suspense><Graph /></Suspense>;
}
