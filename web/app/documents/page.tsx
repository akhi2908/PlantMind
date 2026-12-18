"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useMemo, useState } from "react";
import { useApi } from "@/lib/session";
import { docHitTouchesScope, documentTouchesScope } from "@/lib/hierarchy";
import { useHierarchyPin } from "@/lib/hierarchyPin";
import { enc } from "@/lib/format";
import type { DocHit, DocSummary } from "@/lib/types";
import { ModeNav } from "@/components/ModeNav";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { KNOWLEDGE_LINKS } from "@/lib/modes";
import { Empty, Loading, NodeLink, StatusBadge } from "@/components/ui";

const TYPE_LABELS: Record<string, string> = {
  manual: "Manual",
  sop: "SOP",
  pid: "P&ID",
  business_data: "Business data",
  inspection_report: "Inspection",
  shift_log: "Shift log",
};

function typeLabel(t: string): string {
  return TYPE_LABELS[t] ?? t.replace(/_/g, " ");
}

function yearOf(docDate: string | null | undefined): string | null {
  if (!docDate) return null;
  const y = docDate.slice(0, 4);
  return /^\d{4}$/.test(y) ? y : null;
}

function plantOf(d: { plant?: string | null; id?: string; doc_id?: string }): string | null {
  if (d.plant) return d.plant;
  const id = d.id ?? d.doc_id ?? "";
  const parts = id.split(":");
  return parts.length > 2 ? parts[1] : null;
}

function matchesAsset(d: DocSummary, asset: string): boolean {
  const q = asset.trim().toLowerCase();
  if (!q) return true;
  return d.describes.some(
    (n) => n.id.toLowerCase().includes(q) || n.label.toLowerCase().includes(q) || (n.plant ?? "").toLowerCase() === q,
  );
}

function Search({
  q,
  types,
  plant,
  status,
  asset,
}: {
  q: string;
  types: string[];
  plant: string;
  status: string;
  asset: string;
}) {
  const { scope } = useHierarchyPin();
  const { data, error, loading } = useApi<DocHit[]>(`/documents/search?q=${enc(q)}&k=20`, [q]);
  if (!data || loading) return <Loading error={error} />;
  const hits = data.filter((h) => {
    if (types.length && !types.includes(h.doc_type)) return false;
    if (status && h.status !== status) return false;
    if (plant && plantOf(h) !== plant) return false;
    if (scope && !docHitTouchesScope(h, scope)) return false;
    if (asset.trim()) {
      const a = asset.trim().toLowerCase();
      return h.node_ids.some((id) => id.toLowerCase().includes(a)) || h.title.toLowerCase().includes(a);
    }
    return true;
  });
  if (hits.length === 0) return <Empty>No matches for this search and filters.</Empty>;
  return (
    <div className="hits">
      {hits.map((h, i) => (
        <div key={i} className="card hit">
          <div>
            <Link href={`/documents/${enc(h.doc_id)}#s${enc(h.section)}`}>{h.title}</Link>{" "}
            <span className="muted small">{h.doc_type} rev {h.revision ?? "–"}</span>{" "}
            {h.status === "superseded" && <StatusBadge status="superseded" />}
          </div>
          {h.section && (
            <div className="small">
              <strong>{h.section}</strong>
            </div>
          )}
          <div className="small snippet">
            {h.text.slice(0, 400)}
            {h.text.length > 400 ? "…" : ""}
          </div>
          <div className="small muted">
            covers{" "}
            {h.node_ids
              .filter((n) => !n.startsWith("tag:"))
              .slice(0, 6)
              .map((n) => (
                <NodeLink key={n} id={n} label={n.split(":").pop()} />
              ))}
          </div>
        </div>
      ))}
    </div>
  );
}

function Documents() {
  const params = useSearchParams();
  const router = useRouter();
  const { scope } = useHierarchyPin();
  const [input, setInput] = useState(params.get("q") ?? "");
  const [assetInput, setAssetInput] = useState(params.get("asset") ?? "");
  const q = params.get("q") ?? "";
  const types = (params.get("type")?.split(",").filter(Boolean) ?? []);
  const plant = params.get("plant") ?? "";
  const status = params.get("status") ?? "";
  const year = params.get("year") ?? "";
  const asset = params.get("asset") ?? "";
  const { data, error } = useApi<DocSummary[]>("/documents");

  const set = (k: string, v: string | null) => {
    const p = new URLSearchParams(params.toString());
    if (v) p.set(k, v);
    else p.delete(k);
    const qs = p.toString();
    router.replace(qs ? `/documents?${qs}` : "/documents");
  };

  const applyAsset = (raw: string) => {
    const next = raw.trim();
    setAssetInput(next);
    set("asset", next || null);
  };

  const toggleType = (t: string) => {
    const next = types.includes(t) ? types.filter((x) => x !== t) : [...types, t];
    set("type", next.join(",") || null);
  };

  const clearFilters = () => {
    setAssetInput("");
    const p = new URLSearchParams();
    if (q) p.set("q", q);
    const qs = p.toString();
    router.replace(qs ? `/documents?${qs}` : "/documents");
  };

  const typeOptions = useMemo(() => {
    const fromData = Array.from(new Set((data ?? []).map((d) => d.doc_type).filter(Boolean))).sort();
    return fromData.length ? fromData : Object.keys(TYPE_LABELS);
  }, [data]);

  const plants = useMemo(() => {
    const setP = new Set<string>();
    for (const d of data ?? []) {
      const p = plantOf(d);
      if (p) setP.add(p);
    }
    return Array.from(setP).sort();
  }, [data]);

  const years = useMemo(() => {
    const setY = new Set<string>();
    for (const d of data ?? []) {
      const y = yearOf(d.doc_date);
      if (y) setY.add(y);
    }
    return Array.from(setY).sort().reverse();
  }, [data]);

  const statuses = useMemo(() => {
    const setS = new Set<string>();
    for (const d of data ?? []) if (d.status) setS.add(d.status);
    return Array.from(setS).sort();
  }, [data]);

  const filtered = useMemo(() => {
    if (!data) return [];
    return data.filter((d) => {
      if (types.length && !types.includes(d.doc_type)) return false;
      if (plant && plantOf(d) !== plant) return false;
      if (status && d.status !== status) return false;
      if (year && yearOf(d.doc_date) !== year) return false;
      if (!matchesAsset(d, asset)) return false;
      if (scope && !documentTouchesScope(d, scope)) return false;
      return true;
    });
  }, [data, types, plant, status, year, asset, scope]);

  const filtersOn = types.length > 0 || !!plant || !!status || !!year || !!asset.trim();

  return (
    <div>
      <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
      <h1>Documents</h1>
      <PinnedFilterBanner />
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault();
          set("q", input.trim() || null);
        }}
      >
        <input
          className="search"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Search manuals, procedures, drawings, business data…"
          aria-label="Search documents"
        />
        <button className="primary" type="submit">
          Search
        </button>
        {q && (
          <button
            type="button"
            onClick={() => {
              setInput("");
              set("q", null);
            }}
          >
            Clear search
          </button>
        )}
      </form>

      <div className="filters" role="group" aria-label="Document filters">
        {typeOptions.map((t) => (
          <button
            key={t}
            type="button"
            className={`chip${types.includes(t) ? " on" : ""}`}
            onClick={() => toggleType(t)}
            title={`Show ${typeLabel(t)} documents`}
          >
            {typeLabel(t)}
          </button>
        ))}
        <select value={plant} onChange={(e) => set("plant", e.target.value || null)} aria-label="Plant">
          <option value="">All plants</option>
          {plants.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
          {plant && !plants.includes(plant) && <option value={plant}>{plant}</option>}
        </select>
        <select value={status} onChange={(e) => set("status", e.target.value || null)} aria-label="Status">
          <option value="">All statuses</option>
          {statuses.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
          {status && !statuses.includes(status) && <option value={status}>{status}</option>}
        </select>
        <select value={year} onChange={(e) => set("year", e.target.value || null)} aria-label="Document year">
          <option value="">All years</option>
          {years.map((y) => (
            <option key={y} value={y}>
              {y}
            </option>
          ))}
          {year && !years.includes(year) && <option value={year}>{year}</option>}
        </select>
        <input
          className="filter-asset"
          value={assetInput}
          onChange={(e) => setAssetInput(e.target.value)}
          onBlur={() => applyAsset(assetInput)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              e.preventDefault();
              applyAsset(assetInput);
            }
          }}
          placeholder="Related asset…"
          aria-label="Related asset"
          title="Filter by described asset id or label (Enter or leave field)"
        />
        {filtersOn && (
          <button type="button" className="ghost" onClick={clearFilters}>
            Clear filters
          </button>
        )}
        <span className="muted small">
          {q ? "search" : `${filtered.length} shown`}
          {data && !q ? ` of ${data.length}` : ""}
        </span>
      </div>

      {q ? (
        <Search q={q} types={types} plant={plant} status={status} asset={asset} />
      ) : !data ? (
        <Loading error={error} />
      ) : filtered.length === 0 ? (
        <Empty>{filtersOn ? "No documents match these filters." : "No documents."}</Empty>
      ) : (
        <table className="list">
          <thead>
            <tr>
              <th>Document</th>
              <th>Type</th>
              <th>Rev</th>
              <th>Status</th>
              <th>Date</th>
              <th>Describes</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((d) => (
              <tr key={d.id}>
                <td>
                  <Link href={`/documents/${enc(d.id)}`}>{d.title}</Link>
                  <div className="muted small">{d.id}</div>
                </td>
                <td>{typeLabel(d.doc_type)}</td>
                <td>{d.revision ?? "–"}</td>
                <td>
                  <StatusBadge status={d.status} />
                </td>
                <td className="muted small mono">{d.doc_date ?? "–"}</td>
                <td className="small">
                  {d.describes.slice(0, 5).map((n) => (
                    <NodeLink key={n.id} id={n.id} label={n.label} />
                  ))}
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

export default function DocumentsPage() {
  return (
    <Suspense>
      <Documents />
    </Suspense>
  );
}
