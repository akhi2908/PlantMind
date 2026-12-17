"use client";
import Link from "next/link";
import { useMemo, useState } from "react";
import { useApi } from "@/lib/session";
import { enc } from "@/lib/format";
import { docHitTouchesScope, documentTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import type { DocHit, DocSummary } from "@/lib/types";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { Empty, Loading, NodeLink, StatusBadge } from "@/components/ui";

function Search({ q }: { q: string }) {
  const { scope } = useHierarchyPin();
  const { data, error, loading } = useApi<DocHit[]>(`/documents/search?q=${enc(q)}&k=10`, [q]);
  const hits = useMemo(() => {
    const rows = data ?? [];
    if (!scope) return rows;
    return rows.filter((h) => docHitTouchesScope(h, scope));
  }, [data, scope]);
  if (!data || loading) return <Loading error={error} />;
  if (hits.length === 0) return <Empty>No matches.</Empty>;
  return (
    <div className="hits">
      {hits.map((h, i) => (
        <div key={i} className="card hit">
          <div>
            <Link href={`/documents/${enc(h.doc_id)}#s${enc(h.section)}`}>{h.title}</Link>{" "}
            <span className="muted small">{h.doc_type} rev {h.revision ?? "–"}</span>{" "}
            {h.status === "superseded" && <StatusBadge status="superseded" />}
          </div>
          {h.section && <div className="small"><strong>{h.section}</strong></div>}
          <div className="small snippet">{h.text.slice(0, 400)}{h.text.length > 400 ? "…" : ""}</div>
          <div className="small muted">
            covers {h.node_ids.filter((n) => !n.startsWith("tag:")).slice(0, 6).map((n) => <NodeLink key={n} id={n} label={n.split(":").pop()} />)}
          </div>
        </div>
      ))}
    </div>
  );
}

export default function DocumentsPage() {
  const [input, setInput] = useState("");
  const [q, setQ] = useState("");
  const { scope } = useHierarchyPin();
  const { data, error } = useApi<DocSummary[]>("/documents");
  const docs = useMemo(() => {
    const rows = data ?? [];
    if (!scope) return rows;
    return rows.filter((d) => documentTouchesScope(d, scope));
  }, [data, scope]);
  return (
    <div>
      <h1>Documents</h1>
      <PinnedFilterBanner />
      <form className="row" onSubmit={(e) => { e.preventDefault(); setQ(input.trim()); }}>
        <input className="search" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Search manuals, procedures, drawings, business data…" />
        <button className="primary">Search</button>
        {q && <button type="button" onClick={() => { setQ(""); setInput(""); }}>Clear</button>}
      </form>
      {q ? <Search q={q} /> : !data ? <Loading error={error} /> : docs.length === 0 ? (
        <Empty>No documents match this filter.</Empty>
      ) : (
        <table className="list">
          <thead><tr><th>Document</th><th>Type</th><th>Rev</th><th>Status</th><th>Describes</th></tr></thead>
          <tbody>
            {docs.map((d) => (
              <tr key={d.id}>
                <td><Link href={`/documents/${enc(d.id)}`}>{d.title}</Link><div className="muted small">{d.id}</div></td>
                <td>{d.doc_type}</td>
                <td>{d.revision ?? "–"}</td>
                <td><StatusBadge status={d.status} /></td>
                <td className="small">
                  {d.describes.slice(0, 5).map((n) => <NodeLink key={n.id} id={n.id} label={n.label} />)}
                  {d.describes.length > 5 && <span className="muted"> +{d.describes.length - 5}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
