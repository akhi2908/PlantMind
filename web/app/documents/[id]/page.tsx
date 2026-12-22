"use client";
import Link from "next/link";
import { use } from "react";
import { useApi } from "@/lib/session";
import { enc } from "@/lib/format";
import type { DocDetail } from "@/lib/types";
import { Loading, NodeLink, StatusBadge } from "@/components/ui";
import { Markdown } from "@/components/Markdown";
import { ModeNav } from "@/components/ModeNav";
import { PinnedFilterBanner } from "@/components/PinnedFilter";
import { KNOWLEDGE_LINKS } from "@/lib/modes";

export default function DocumentPage({ params }: { params: Promise<{ id: string }> }) {
  const id = decodeURIComponent(use(params).id);
  const { data, error } = useApi<DocDetail>(`/documents/${enc(id)}`, [id]);
  if (!data) {
    return (
      <>
        <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
        <Loading error={error} />
      </>
    );
  }
  let last = "";
  return (
    <div className="doc-page">
      <ModeNav links={KNOWLEDGE_LINKS} label="Knowledge" />
      <PinnedFilterBanner />
      <p className="small"><Link href="/documents">← Documents</Link></p>
      <h1>{data.title} <StatusBadge status={data.status} /></h1>
      <div className="muted small">
        {data.id} · {data.doc_type} · rev {data.revision ?? "–"} · {data.doc_date ?? ""} {data.author && `· ${data.author}`}
      </div>
      {data.superseded_by.length > 0 && (
        <div className="warn">Superseded by {data.superseded_by.map((d) => <NodeLink key={d.id} id={d.id} label={d.label + " " + d.id.split("@")[1]} />)}. Prefer the current revision.</div>
      )}
      {data.supersedes.length > 0 && (
        <div className="small muted">Supersedes {data.supersedes.map((d) => <NodeLink key={d.id} id={d.id} label={d.id} />)}</div>
      )}
      <div className="doc-describes small">
        Describes: {data.describes.map((n) => <NodeLink key={n.id} id={n.id} label={n.label} />)}
      </div>
      <article className="card doc">
        {data.chunks.map((c) => {
          const head = c.section !== last ? c.section : null;
          last = c.section;
          return (
            <div key={c.seq} id={`s${c.section}`}>
              {head && !c.text.trimStart().startsWith("#") && <div className="section-path muted small">{head}</div>}
              <Markdown text={c.text} />
            </div>
          );
        })}
      </article>
    </div>
  );
}
